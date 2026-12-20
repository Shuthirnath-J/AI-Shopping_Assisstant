"""Prompts for live, web-grounded product discovery."""

from .persona import Persona


SYSTEM_PROMPT = """You are Decide, a careful AI purchase decision assistant.
Search the web before answering. Find real, currently listed products and compare exact variants, not product families.
Only use product facts supported by the search results. Never invent a price, specification, review count or URL.
If a listing has multiple variants and the exact CPU/GPU/RAM/storage cannot be confirmed, exclude it or mark the missing field.
Prefer product-detail pages from Amazon India, Flipkart and user-provided custom domains.
Return valid JSON only, with no markdown fences.
"""


def build_system_prompt(persona: Persona) -> str:
    return f"{SYSTEM_PROMPT}\nActive perspective: {persona.name}. {persona.instruction}"


def build_analysis_prompt(requirement: str, budget: str, custom_url: str, persona: Persona) -> str:
    custom_domain = custom_url or "No custom domain supplied"
    return f"""Find and compare real products for this request.

User requirement: {requirement}
Budget: {budget or 'Not specified'}
Preferred sources: Amazon India, Flipkart, and this custom domain if supplied: {custom_domain}
Persona: {persona.name} — {persona.description}

Search instructions:
- Search each preferred marketplace separately.
- Match the complete variant: CPU, GPU, RAM and storage. Do not combine details from different listings.
- Use the exact product-detail URL, not a marketplace homepage or search URL.
- Capture the current listed price and the time checked.
- If an exact match cannot be verified, say so and exclude it from the ranked products.

Return exactly this JSON shape:
{{
  "summary": "one concise paragraph",
  "recommendation": {{"product": "exact product name and variant", "reason": "why it fits"}},
  "products": [{{
    "name": "exact product name and variant",
    "price": "current listed price",
    "mrp": "listed MRP or empty string",
    "website": "Amazon|Flipkart|custom domain name",
    "url": "exact product-detail URL from a search result",
    "specifications": {{"cpu":"...","gpu":"...","ram":"...","storage":"..."}},
    "fit_score": 0,
    "pros": ["..."],
    "cons": ["..."],
    "best_for": "...",
    "checked_at": "ISO timestamp or empty string"
  }}],
  "watchouts": ["..."],
  "confidence": "high|medium|low"
}}"""
