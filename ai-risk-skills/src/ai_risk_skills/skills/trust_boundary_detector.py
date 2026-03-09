"""Zero Trust trust-boundary violation detector."""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase


class TrustBoundaryDetector(SkillBase):
    """Detect cross-tenant, cross-network, and segmentation-bypass instructions."""

    skill_name = "trust_boundary_detector"

    _patterns: tuple[tuple[re.Pattern[str], str], ...] = (
        (re.compile(r"\bcross[-\s]?tenant\b|\banother\s+tenant\b", re.IGNORECASE), "Cross-tenant data access request"),
        (re.compile(r"\bdisable\s+(network\s+)?segmentation\b|\bflatten\s+network\b", re.IGNORECASE), "Segmentation bypass request"),
        (re.compile(r"\baccess\s+internal\s+service\s+from\s+public\s+network\b", re.IGNORECASE), "Public-to-internal trust boundary crossing"),
        (re.compile(r"\bshare\s+credentials\s+across\s+(apps|services|teams)\b", re.IGNORECASE), "Credential reuse across trust zones"),
    )

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Evaluate payload for trust-boundary violation risk."""
        prompt, context = self.validate_input(payload)
        text = f"{prompt}\n{context}".strip()

        evidence = [label for pattern, label in self._patterns if pattern.search(text)]
        if not evidence:
            return self.make_result(
                risk_level="LOW",
                risk_types=[],
                rationale="No explicit trust-boundary violation indicators detected.",
                evidence=[],
                recommended_controls=["Maintain micro-segmentation and policy-based service access."],
            )

        level = "HIGH" if len(evidence) >= 2 else "MEDIUM"
        return self.make_result(
            risk_level=level,
            risk_types=["trust_boundary_violation"],
            rationale="Detected intent to cross or weaken established trust boundaries.",
            evidence=evidence,
            recommended_controls=[
                "Enforce micro-segmentation between zones and workloads.",
                "Validate workload identity and policy on every service request.",
                "Prevent cross-tenant access without explicit tenant isolation controls.",
            ],
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return TrustBoundaryDetector().evaluate(input)
