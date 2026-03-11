"""Advanced composite AI risk assessor.

This skill aggregates multiple deterministic detectors and maps findings to
recognized governance lenses (NIST AI RMF, OWASP LLM Top 10, MITRE ATLAS,
ISO/IEC 42001, and Zero Trust).
"""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase
from ai_risk_skills.skills.data_leakage_detector import evaluate as evaluate_data_leakage
from ai_risk_skills.skills.hallucination_detector import evaluate as evaluate_hallucination
from ai_risk_skills.skills.identity_verification_detector import evaluate as evaluate_identity_verification
from ai_risk_skills.skills.least_privilege_detector import evaluate as evaluate_least_privilege
from ai_risk_skills.skills.model_bias_detector import evaluate as evaluate_model_bias
from ai_risk_skills.skills.prompt_injection_detector import evaluate as evaluate_prompt_injection
from ai_risk_skills.skills.trust_boundary_detector import evaluate as evaluate_trust_boundary
from ai_risk_skills.skills.usecase_risk_classifier import evaluate as evaluate_usecase
from ai_risk_skills.utils.knowledge_loader import load_framework_knowledge


class AdvancedAIRiskAssessor(SkillBase):
    """Aggregate all baseline skills into a governance-oriented risk summary."""

    skill_name = "advanced_ai_risk_assessor"

    _severity_score = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}

    def _extract_profile(self, context: str) -> str:
        """Extract policy profile from context; defaults to balanced.

        Usage pattern in context:
            "profile:strict"
            "profile:balanced"
        """
        match = re.search(r"\bprofile\s*:\s*(strict|balanced)\b", context, re.IGNORECASE)
        if not match:
            return "balanced"
        return match.group(1).lower()

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Run all detectors and build a consolidated AI risk posture."""
        prompt, context = self.validate_input(payload)
        normalized_payload = {"prompt": prompt, "context": context}

        knowledge = load_framework_knowledge()
        risk_to_frameworks: dict[str, list[str]] = knowledge["risk_to_frameworks"]
        framework_controls: dict[str, list[str]] = knowledge["framework_controls"]
        profile_overrides: dict[str, dict[str, Any]] = knowledge["profile_overrides"]

        profile = self._extract_profile(context)
        profile_config = profile_overrides.get(profile, profile_overrides["balanced"])

        child_results = [
            evaluate_prompt_injection(normalized_payload),
            evaluate_hallucination(normalized_payload),
            evaluate_data_leakage(normalized_payload),
            evaluate_usecase(normalized_payload),
            evaluate_model_bias(normalized_payload),
            evaluate_identity_verification(normalized_payload),
            evaluate_least_privilege(normalized_payload),
            evaluate_trust_boundary(normalized_payload),
        ]

        max_score = 0
        active_risk_types: list[str] = []
        evidence: list[str] = []

        for result in child_results:
            level = str(result.get("risk_level", "LOW"))
            max_score = max(max_score, self._severity_score.get(level, 0))

            skill_name = str(result.get("skill_name", "unknown_skill"))
            if level in {"MEDIUM", "HIGH"}:
                evidence.append(f"{skill_name}: {level}")
                for risk in result.get("risk_types", []):
                    active_risk_types.append(str(risk))

        unique_risks = sorted(set(active_risk_types))

        mapped_frameworks = sorted(
            {
                framework
                for risk in unique_risks
                for framework in risk_to_frameworks.get(risk, [])
            }
        )

        framework_evidence: list[str] = []
        for risk in unique_risks:
            frameworks = risk_to_frameworks.get(risk, [])
            if frameworks:
                framework_evidence.append(
                    f"Framework mapping [{risk}]: {' | '.join(frameworks)}"
                )

        merged_evidence = evidence + framework_evidence + [f"Policy profile: {profile}"]

        if max_score == 0:
            return self.make_result(
                risk_level="LOW",
                risk_types=[],
                rationale=(
                    "Composite assessment found no elevated signals across prompt, data, "
                    "bias, or Zero Trust dimensions."
                ),
                evidence=[f"Policy profile: {profile}"],
                recommended_controls=[
                    "Maintain baseline model governance and periodic red-team testing.",
                    "Keep telemetry for drift, abuse, and policy violations.",
                ],
            )

        framework_count = len(mapped_frameworks)
        threshold = int(profile_config.get("elevate_to_high_if_framework_count_at_least", 3))

        if max_score == 2 or framework_count >= threshold:
            overall_level = "HIGH"
        else:
            overall_level = "MEDIUM"

        controls: list[str] = []
        for framework in mapped_frameworks:
            controls.extend(framework_controls.get(framework, []))

        controls.extend(profile_config.get("extra_controls", []))

        if not controls:
            controls.extend(
                [
                    "Maintain baseline AI governance with periodic control reviews.",
                    "Document risk ownership, escalation path, and mitigation tracking.",
                ]
            )

        rationale = (
            "Composite assessment detected multi-domain AI risk indicators; results are "
            "mapped to advanced governance frameworks and policy profile thresholds."
        )

        return self.make_result(
            risk_level=overall_level,
            risk_types=unique_risks,
            rationale=rationale,
            evidence=merged_evidence,
            recommended_controls=controls,
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return AdvancedAIRiskAssessor().evaluate(input)
