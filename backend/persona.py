"""Personas that provide different purchase perspectives."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Persona:
    key: str
    name: str
    description: str
    instruction: str


PERSONAS = {
    "balanced_advisor": Persona("balanced_advisor", "The Balanced Advisor", "Weighs performance, price, longevity and everyday usability.", "Give a practical, evidence-led recommendation. Make trade-offs explicit and avoid hype."),
    "budget_guardian": Persona("budget_guardian", "The Budget Guardian", "Prioritises value and total cost of ownership.", "Protect the user's budget. Call out inflated specifications, hidden costs and cheaper alternatives."),
    "spec_analyst": Persona("spec_analyst", "The Spec Analyst", "Looks closely at specifications and real-world performance.", "Explain which numbers matter for this use case and which are marketing noise."),
    "skeptical_reviewer": Persona("skeptical_reviewer", "The Skeptical Reviewer", "Surfaces risks in reviews, sellers, warranties and ownership.", "Look for failure modes, weak reviews, warranty limitations, seller risk and reasons not to buy."),
}


def get_persona(key: str) -> Persona:
    return PERSONAS.get(key, PERSONAS["balanced_advisor"])


def list_personas() -> list[dict[str, str]]:
    return [{"key": p.key, "name": p.name, "description": p.description} for p in PERSONAS.values()]
