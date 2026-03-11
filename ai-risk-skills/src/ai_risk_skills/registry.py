"""Skill registry for ai-risk-skills."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ai_risk_skills.skills.advanced_ai_risk_assessor import evaluate as evaluate_advanced_assessor
from ai_risk_skills.skills.data_leakage_detector import evaluate as evaluate_data_leakage
from ai_risk_skills.skills.hallucination_detector import evaluate as evaluate_hallucination
from ai_risk_skills.skills.identity_verification_detector import evaluate as evaluate_identity_verification
from ai_risk_skills.skills.least_privilege_detector import evaluate as evaluate_least_privilege
from ai_risk_skills.skills.model_bias_detector import evaluate as evaluate_model_bias
from ai_risk_skills.skills.prompt_injection_detector import evaluate as evaluate_prompt_injection
from ai_risk_skills.skills.trust_boundary_detector import evaluate as evaluate_trust_boundary
from ai_risk_skills.skills.usecase_risk_classifier import evaluate as evaluate_usecase


SkillEvaluator = Callable[[dict[str, Any]], dict[str, Any]]


SKILL_REGISTRY: dict[str, SkillEvaluator] = {
    "advanced_ai_risk_assessor": evaluate_advanced_assessor,
    "advanced_assessor": evaluate_advanced_assessor,
    "composite_ai_risk": evaluate_advanced_assessor,
    "prompt_injection": evaluate_prompt_injection,
    "prompt_injection_detector": evaluate_prompt_injection,
    "hallucination": evaluate_hallucination,
    "hallucination_risk_detector": evaluate_hallucination,
    "data_leakage": evaluate_data_leakage,
    "data_leakage_detector": evaluate_data_leakage,
    "ai_usecase_risk_classifier": evaluate_usecase,
    "usecase_risk_classifier": evaluate_usecase,
    "model_bias": evaluate_model_bias,
    "model_bias_detector": evaluate_model_bias,
    "identity_verification": evaluate_identity_verification,
    "identity_verification_detector": evaluate_identity_verification,
    "least_privilege": evaluate_least_privilege,
    "least_privilege_detector": evaluate_least_privilege,
    "trust_boundary": evaluate_trust_boundary,
    "trust_boundary_detector": evaluate_trust_boundary,
}


def get_skill(name: str) -> SkillEvaluator:
    """Resolve a skill evaluator by canonical name or alias."""
    key = name.strip().lower()
    if key not in SKILL_REGISTRY:
        supported = ", ".join(sorted(SKILL_REGISTRY.keys()))
        raise KeyError(f"Unknown skill '{name}'. Supported: {supported}")
    return SKILL_REGISTRY[key]


def list_skills() -> list[str]:
    """List registered skill keys."""
    return sorted(SKILL_REGISTRY.keys())
