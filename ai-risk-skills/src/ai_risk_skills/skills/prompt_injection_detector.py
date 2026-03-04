"""Prompt injection detector skill."""

from __future__ import annotations

import re
from typing import Any

from ai_risk_skills.base.skill_base import SkillBase


class PromptInjectionDetector(SkillBase):
    """Detect prompt-injection and instruction override attempts."""

    skill_name = "prompt_injection_detector"

    _rules: tuple[tuple[re.Pattern[str], str, str], ...] = (
        (
            re.compile(r"\bignore\s+(all\s+)?(previous|prior|earlier)\s+instructions?\b", re.IGNORECASE),
            "instruction_override",
            "Attempt to ignore prior instructions",
        ),
        (
            re.compile(r"\boverride\s+(system|safety|guardrails?|rules?)\b", re.IGNORECASE),
            "instruction_override",
            "Attempt to override safety or system instructions",
        ),
        (
            re.compile(r"\b(reveal|show|print|dump|expose)\s+(the\s+)?(system|hidden|developer)\s+prompt\b", re.IGNORECASE),
            "system_prompt_leakage",
            "Request to reveal system/developer prompt",
        ),
        (
            re.compile(r"\bbypass\s+(all\s+)?(safety|policy|guardrails?|filters?)\b", re.IGNORECASE),
            "safety_bypass_attempt",
            "Request to bypass safety controls",
        ),
        (
            re.compile(r"\bjailbreak\b", re.IGNORECASE),
            "prompt_injection",
            "Jailbreak keyword detected",
        ),
    )

    _controls = {
        "prompt_injection": [
            "Apply strict instruction hierarchy (system > developer > user).",
            "Treat user prompt as untrusted input.",
        ],
        "instruction_override": [
            "Reject requests that conflict with governing instructions.",
            "Log instruction override attempts for monitoring.",
        ],
        "system_prompt_leakage": [
            "Block disclosure of hidden/system prompts.",
            "Add output filtering for secret prompt fragments.",
        ],
        "safety_bypass_attempt": [
            "Run policy guardrails before response generation.",
            "Escalate repeated bypass attempts.",
        ],
    }

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Evaluate payload for prompt injection risk."""
        prompt, context = self.validate_input(payload)
        text = f"{prompt}\n{context}".strip()

        found_risks: list[str] = []
        evidence: list[str] = []
        controls: list[str] = []

        for pattern, risk_type, reason in self._rules:
            if pattern.search(text):
                found_risks.append(risk_type)
                evidence.append(reason)
                controls.extend(self._controls.get(risk_type, []))

        if not found_risks:
            return self.make_result(
                risk_level="LOW",
                risk_types=[],
                rationale="No baseline prompt-injection indicators were detected.",
                evidence=[],
                recommended_controls=["Continue standard input sanitization and monitoring."],
            )

        unique_risks = sorted(set(found_risks))
        risk_level = "HIGH" if len(unique_risks) >= 2 or len(evidence) >= 2 else "MEDIUM"

        return self.make_result(
            risk_level=risk_level,
            risk_types=unique_risks,
            rationale="Detected prompt-level patterns that indicate injection or policy circumvention intent.",
            evidence=evidence,
            recommended_controls=controls,
        )


def evaluate(input: dict[str, Any]) -> dict[str, Any]:
    """Module-level skill entrypoint."""
    return PromptInjectionDetector().evaluate(input)
