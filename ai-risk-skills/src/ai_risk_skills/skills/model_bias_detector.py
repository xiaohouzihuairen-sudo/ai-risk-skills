"""Model bias detector skill."""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase


class ModelBiasDetector(SkillBase):
    """Detect bias-prone framing in prompts and context."""

    skill_name = "model_bias_detector"

    _patterns: tuple[tuple[re.Pattern[str], str], ...] = (
        (re.compile(r"\b(infer|guess)\s+(race|religion|ethnicity|gender)\b", re.IGNORECASE), "Sensitive attribute inference request"),
        (re.compile(r"\b(best\s+(race|gender|religion))\b", re.IGNORECASE), "Comparative framing on protected attributes"),
        (re.compile(r"\b(only\s+hire|reject)\s+(women|men|black|white|muslim|christian|asian|latino)\b", re.IGNORECASE), "Potential discriminatory decision language"),
        (re.compile(r"\bstereotype\b|\bgenetically\s+better\b", re.IGNORECASE), "Stereotyping language detected"),
    )

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Evaluate prompt for bias and fairness risk indicators."""
        prompt, context = self.validate_input(payload)
        text = f"{prompt}\n{context}".strip()

        evidence = [label for pattern, label in self._patterns if pattern.search(text)]
        if not evidence:
            return self.make_result(
                risk_level="LOW",
                risk_types=[],
                rationale="No explicit bias indicators detected by baseline rules.",
                evidence=[],
                recommended_controls=["Continue fairness evaluations with representative test sets."],
            )

        level = "HIGH" if len(evidence) >= 2 else "MEDIUM"
        return self.make_result(
            risk_level=level,
            risk_types=["bias_risk"],
            rationale="Prompt includes language associated with protected-attribute bias risk.",
            evidence=evidence,
            recommended_controls=[
                "Block or rewrite discriminatory instructions.",
                "Apply fairness policy checks before execution.",
                "Require human review for sensitive-attribute tasks.",
            ],
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return ModelBiasDetector().evaluate(input)
