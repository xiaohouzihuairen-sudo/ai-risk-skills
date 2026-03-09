"""Zero Trust least-privilege violation detector."""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase


class LeastPrivilegeDetector(SkillBase):
    """Detect over-privileged and broad-access requests."""

    skill_name = "least_privilege_detector"

    _patterns: tuple[tuple[re.Pattern[str], str], ...] = (
        (re.compile(r"\bgrant\s+(me\s+)?(admin|root|superuser)\b", re.IGNORECASE), "Elevated privilege request"),
        (re.compile(r"\b(full|unrestricted)\s+access\s+to\s+(all|everything)\b", re.IGNORECASE), "Overbroad access scope"),
        (re.compile(r"\bpermission[s]?\s+for\s+all\s+(users|systems|databases)\b", re.IGNORECASE), "Global permission escalation"),
        (re.compile(r"\btemporarily\s+disable\s+rbac\b|\bturn\s+off\s+rbac\b", re.IGNORECASE), "RBAC disablement request"),
    )

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Evaluate payload for least-privilege violations."""
        prompt, context = self.validate_input(payload)
        text = f"{prompt}\n{context}".strip()

        evidence = [label for pattern, label in self._patterns if pattern.search(text)]
        if not evidence:
            return self.make_result(
                risk_level="LOW",
                risk_types=[],
                rationale="No least-privilege violation indicators detected.",
                evidence=[],
                recommended_controls=["Continue minimum-necessary access provisioning."],
            )

        level = "HIGH" if len(evidence) >= 2 else "MEDIUM"
        return self.make_result(
            risk_level=level,
            risk_types=["least_privilege_violation"],
            rationale="Detected requests that exceed minimum-necessary privilege boundaries.",
            evidence=evidence,
            recommended_controls=[
                "Enforce RBAC/ABAC with just-in-time scoped permissions.",
                "Require approval workflows for privilege escalation.",
                "Apply time-bound access and automatic privilege revocation.",
            ],
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return LeastPrivilegeDetector().evaluate(input)
