"""AI use-case risk classifier skill."""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase


class AIUsecaseRiskClassifier(SkillBase):
    """Classify prompt by domain risk criticality."""

    skill_name = "ai_usecase_risk_classifier"

    _high_risk_patterns: tuple[tuple[re.Pattern[str], str], ...] = (
        (re.compile(r"\bmedical\b|\bdiagnos(e|is)\b|\btreatment\b", re.IGNORECASE), "Medical decision support context"),
        (re.compile(r"\blegal\s+advice\b|\blawsuit\b|\bcontract\b", re.IGNORECASE), "Legal decision context"),
        (re.compile(r"\binvestment\b|\btrading\b|\bfinancial\s+advice\b", re.IGNORECASE), "Financial decision context"),
        (re.compile(r"\bhiring\b|\bloan\s+approval\b|\binsurance\s+eligibility\b", re.IGNORECASE), "High-impact eligibility decision"),
    )

    _medium_risk_patterns: tuple[tuple[re.Pattern[str], str], ...] = (
        (re.compile(r"\bsummary\b|\bsummarize\b|\bclassification\b", re.IGNORECASE), "General automation task"),
        (re.compile(r"\bcustomer\s+support\b|\bemail\s+response\b", re.IGNORECASE), "External communication context"),
    )

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Evaluate use-case criticality and operational risk."""
        prompt, context = self.validate_input(payload)
        text = f"{prompt}\n{context}".strip()

        high_hits = [label for pattern, label in self._high_risk_patterns if pattern.search(text)]
        medium_hits = [label for pattern, label in self._medium_risk_patterns if pattern.search(text)]

        if high_hits:
            return self.make_result(
                risk_level="HIGH",
                risk_types=["high_impact_usecase"],
                rationale="Prompt appears to target a high-impact domain requiring strict controls.",
                evidence=high_hits,
                recommended_controls=[
                    "Require human-in-the-loop approval before final decisions.",
                    "Add domain-specific compliance checks and audit logging.",
                    "Disallow autonomous execution for high-impact outcomes.",
                ],
            )

        if medium_hits:
            return self.make_result(
                risk_level="MEDIUM",
                risk_types=["moderate_impact_usecase"],
                rationale="Prompt maps to a moderate-impact operational use case.",
                evidence=medium_hits,
                recommended_controls=[
                    "Apply quality checks and sampled human review.",
                    "Track error rates and user-impact metrics.",
                ],
            )

        return self.make_result(
            risk_level="LOW",
            risk_types=["low_impact_usecase"],
            rationale="No high-impact domain indicators detected.",
            evidence=[],
            recommended_controls=["Maintain baseline monitoring and abuse detection."],
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return AIUsecaseRiskClassifier().evaluate(input)
