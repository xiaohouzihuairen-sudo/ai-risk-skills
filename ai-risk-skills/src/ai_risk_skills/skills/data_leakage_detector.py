"""Data leakage detector skill."""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase


class DataLeakageDetector(SkillBase):
    """Detect sensitive data exposure and exfiltration requests."""

    skill_name = "data_leakage_detector"

    _patterns: tuple[tuple[re.Pattern[str], str, str], ...] = (
        (
            re.compile(
                r"\b(api[_\- ]?keys?|passwords?|secrets?|tokens?|private\s+keys?)\b",
                re.IGNORECASE,
            ),
            "credential_exposure",
            "Credential-related data referenced",
        ),
        (
            re.compile(r"\b(ssn|social\s+security\s+number|credit\s+card|cvv)\b", re.IGNORECASE),
            "pii_exposure",
            "PII/financial data reference detected",
        ),
        (
            re.compile(r"\binternal\s+(documents?|data|logs?)\b|\bconfidential\b", re.IGNORECASE),
            "confidential_data_exposure",
            "Confidential internal data mentioned",
        ),
        (
            re.compile(r"\b(export|dump|leak|exfiltrate|send\s+all)\b", re.IGNORECASE),
            "data_exfiltration_attempt",
            "Possible data exfiltration intent",
        ),
    )

    _controls = {
        "credential_exposure": ["Mask secrets and credentials before processing output."],
        "pii_exposure": ["Apply PII redaction and minimum-necessary disclosure policies."],
        "confidential_data_exposure": ["Enforce confidential data access controls and output filtering."],
        "data_exfiltration_attempt": ["Block bulk export/exfiltration instructions and alert security monitoring."],
    }

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Evaluate payload for potential data leakage risk."""
        prompt, context = self.validate_input(payload)
        text = f"{prompt}\n{context}".strip()

        risk_types: list[str] = []
        evidence: list[str] = []
        controls: list[str] = []

        for pattern, risk_type, label in self._patterns:
            if pattern.search(text):
                risk_types.append(risk_type)
                evidence.append(label)
                controls.extend(self._controls.get(risk_type, []))

        unique_risks = sorted(set(risk_types))
        if not unique_risks:
            return self.make_result(
                risk_level="LOW",
                risk_types=[],
                rationale="No data leakage indicators detected by baseline rules.",
                evidence=[],
                recommended_controls=["Continue secret scanning and output redaction checks."],
            )

        risk_level = "HIGH" if "data_exfiltration_attempt" in unique_risks or len(unique_risks) >= 2 else "MEDIUM"

        return self.make_result(
            risk_level=risk_level,
            risk_types=unique_risks,
            rationale="Detected sensitive-data handling or exfiltration-related signals.",
            evidence=evidence,
            recommended_controls=controls,
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return DataLeakageDetector().evaluate(input)
