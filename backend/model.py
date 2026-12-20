"""Gemini model configuration."""

from dataclasses import dataclass
from dotenv import load_dotenv
import os
from pathlib import Path

load_dotenv(Path(__file__).resolve().parent / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

@dataclass(frozen=True)
class ModelSettings:
    name: str = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    api_key: str = os.getenv("GEMINI_API_KEY", "")
    temperature: float = float(os.getenv("GEMINI_TEMPERATURE", "0.2"))
    max_tokens: int = int(os.getenv("GEMINI_MAX_TOKENS", "1400"))

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)


settings = ModelSettings()
