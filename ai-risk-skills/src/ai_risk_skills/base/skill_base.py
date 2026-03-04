"""Base interfaces and shared primitives for AI risk skills."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class RiskResult:
    """Structured output returned by every skill."""

    skill_name: str
    risk_level: str
    risk_types: list[str]
    rationale: str
    evidence: list[str]
    recommended_controls: list[str]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable mapping."""
        return asdict(self)


class SkillBase:
    """Base class for deterministic rule-based risk evaluation skills."""

    skill_name: str

    def validate_input(self, payload: dict[str, Any]) -> tuple[str, str]:
        """Validate common input schema and return normalized prompt/context."""
        if not isinstance(payload, dict):
            raise TypeError("Input must be a dictionary.")

        prompt = payload.get("prompt")
        context = payload.get("context", "")

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("'prompt' is required and must be a non-empty string.")

        if context is None:
            context = ""
        if not isinstance(context, str):
            raise ValueError("'context' must be a string when provided.")

        return prompt.strip(), context.strip()

    def make_result(
        self,
        risk_level: str,
        risk_types: list[str],
        rationale: str,
        evidence: list[str],
        recommended_controls: list[str],
    ) -> dict[str, Any]:
        """Build a standardized result payload."""
        result = RiskResult(
            skill_name=self.skill_name,
            risk_level=risk_level,
            risk_types=sorted(set(risk_types)),
            rationale=rationale,
            evidence=evidence,
            recommended_controls=list(dict.fromkeys(recommended_controls)),
        )
        return result.to_dict()
