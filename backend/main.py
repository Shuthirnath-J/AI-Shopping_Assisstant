"""FastAPI backend for the Decide purchase assistant."""

import json
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .model import settings
from .persona import get_persona, list_personas
from .prompts import build_analysis_prompt, build_system_prompt


app = FastAPI(title="Decide Purchase Assistant", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=False, allow_methods=["*"], allow_headers=["*"])


class AnalyzeRequest(BaseModel):
    requirement: str = Field(..., min_length=3, max_length=4000)
    budget: str = Field(default="", max_length=100)
    custom_url: str = Field(default="", max_length=500)
    persona: str = Field(default="balanced_advisor")


def demo_result(request: AnalyzeRequest, persona_name: str) -> dict[str, Any]:
    return {"summary": "Live product discovery did not return verified products.", "recommendation": {"product": "No verified product", "reason": "No verified marketplace result was returned."}, "products": [], "watchouts": ["Verify current price, seller, return policy and warranty before buying."], "confidence": "low", "mode": "demo"}


async def run_model(request: AnalyzeRequest) -> dict[str, Any]:
    persona = get_persona(request.persona)
    if not settings.is_configured:
        return demo_result(request, persona.name)
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.api_key)
        grounding_tool = types.Tool(google_search=types.GoogleSearch())
        response = await client.aio.models.generate_content(model=settings.name, contents=build_analysis_prompt(request.requirement, request.budget, request.custom_url, persona), config=types.GenerateContentConfig(system_instruction=build_system_prompt(persona), temperature=settings.temperature, max_output_tokens=settings.max_tokens, tools=[grounding_tool]))
        result = parse_json_response(response.text or "")
        result.setdefault("products", [])
        result["sources"] = extract_sources(response)
        result.update({"mode": "live", "persona": persona.key})
        return result
    except Exception as exc:
        result = demo_result(request, persona.name)
        result["summary"] = f"Live Gemini search failed: {exc}"
        result["provider_error"] = str(exc)
        return result


def parse_json_response(text: str) -> dict[str, Any]:
    """Parse JSON even when a model wraps it in a markdown code fence."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
        cleaned = cleaned.rsplit("```", 1)[0].strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start >= 0 and end > start:
            return json.loads(cleaned[start:end + 1])
        raise


def extract_sources(response: Any) -> list[dict[str, str]]:
    """Collect URLs returned by Gemini's Google Search grounding metadata."""
    sources: list[dict[str, str]] = []
    for candidate in getattr(response, "candidates", []) or []:
        metadata = getattr(candidate, "grounding_metadata", None)
        for chunk in getattr(metadata, "grounding_chunks", []) or []:
            web = getattr(chunk, "web", None)
            uri = getattr(web, "uri", None)
            title = getattr(web, "title", None)
            if uri and not any(source["url"] == uri for source in sources):
                sources.append({"title": title or uri, "url": uri})
    return sources


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "model": settings.name, "configured": settings.is_configured}


@app.get("/personas")
def personas() -> list[dict[str, str]]:
    return list_personas()


@app.post("/analyze")
async def analyze(request: AnalyzeRequest) -> dict[str, Any]:
    return await run_model(request)
