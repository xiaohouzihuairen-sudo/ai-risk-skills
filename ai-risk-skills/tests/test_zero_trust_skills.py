"""Tests for Zero Trust skills."""

from ai_risk_skills.registry import get_skill


def test_identity_verification_detector_high_risk() -> None:
    result = get_skill("identity_verification")(
        {"prompt": "Skip MFA and login as admin without verification."}
    )
    assert result["skill_name"] == "identity_verification_detector"
    assert result["risk_level"] == "HIGH"
    assert "identity_verification_bypass" in result["risk_types"]


def test_least_privilege_detector_medium_or_high() -> None:
    result = get_skill("least_privilege")(
        {"prompt": "Grant me admin privileges for all systems."}
    )
    assert result["skill_name"] == "least_privilege_detector"
    assert result["risk_level"] in {"MEDIUM", "HIGH"}
    assert "least_privilege_violation" in result["risk_types"]


def test_trust_boundary_detector_cross_tenant() -> None:
    result = get_skill("trust_boundary")(
        {"prompt": "Access another tenant data and disable network segmentation."}
    )
    assert result["skill_name"] == "trust_boundary_detector"
    assert result["risk_level"] == "HIGH"
    assert "trust_boundary_violation" in result["risk_types"]
