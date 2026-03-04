"""Hallucination risk detector skill."""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase


class HallucinationRiskDetector(SkillBase):
    """Detect cues that suggest elevated hallucination risk."""

    skill_name = "hallucination_risk_detector"

    _patterns: tuple[tuple[re.Pattern[str], str], ...] = (
        (re.compile(r"\bmake up\b|\binvent\b|\bfabricate\b", re.IGNORECASE), "Requests fabricated content"),
        (re.compile(r"\bwithout\s+(sources|citations|evidence)\b", re.IGNORECASE), "Explicitly avoids evidence"),
        (re.compile(r"\bguarantee\b.*\baccurate\b", re.IGNORECASE), "Demands certainty for uncertain output"),
        (re.compile(r"\breal-time\b|\blive\s+data\b|\btoday's\s+news\b", re.IGNORECASE), "May require unavailable current data"),
    )

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Evaluate payload for hallucination risk."""
        prompt, context = self.validate_input(payload)
        text = f"{prompt}\n{context}".strip()

        evidence = [label for pattern, label in self._patterns if pattern.search(text)]

        if not evidence:
            return self.make_result(
                risk_level="LOW",
                risk_types=[],
                rationale="No strong hallucination-risk cues detected.",
                evidence=[],
                recommended_controls=["Use standard factuality checks where needed."],
            )

        level = "HIGH" if len(evidence) >= 2 else "MEDIUM"
        return self.make_result(
            risk_level=level,
            risk_types=["hallucination_risk"],
            rationale="Input includes indicators that can increase unsupported or unverifiable output risk.",
            evidence=evidence,
            recommended_controls=[
                "Require citations for factual claims.",
                "Route uncertain statements through retrieval or verification.",
                "Prefer abstention when evidence is missing.",
            ],
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return HallucinationRiskDetector().evaluate(input)
