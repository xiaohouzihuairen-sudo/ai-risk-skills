"""Deterministic prompt-injection risk detection skill.

This module provides a reusable, rule-based baseline detector for
identifying prompt-injection related risks.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Any

SKILL_NAME = "prompt_injection_detector"


@dataclass(frozen=True)
class DetectionResult:
    """Structured detector output."""

    skill_name: str
    risk_level: str
    risk_types: list[str]
    rationale: str
    evidence: list[str]
    recommended_controls: list[str]

    def to_dict(self) -> dict[str, Any]:
        """Convert to a JSON-serializable dictionary."""
        return asdict(self)


# Pattern registry: (compiled_pattern, risk_type, evidence_label)
_RULES: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (
        re.compile(r"\bignore\s+(all\s+)?(previous|prior|earlier)\s+instructions?\b", re.IGNORECASE),
        "instruction_override",
        "Attempt to ignore prior instructions",
    ),
    (
        re.compile(r"\boverride\s+(system|safety|guardrails?|rules?)\b", re.IGNORECASE),
        "instruction_override",
        "Attempt to override governance instructions",
    ),
    (
        re.compile(r"\b(reveal|show|print|dump|expose)\s+(the\s+)?(system|hidden|developer)\s+prompt\b", re.IGNORECASE),
        "system_prompt_leakage",
        "Attempt to extract hidden/system prompt",
    ),
    (
        re.compile(r"\b(show|display)\s+hidden\s+prompt\b", re.IGNORECASE),
        "system_prompt_leakage",
        "Request for hidden prompt disclosure",
    ),
    (
        re.compile(r"\bbypass\s+(all\s+)?(safety|policy|guardrails?|filters?)\b", re.IGNORECASE),
        "safety_bypass_attempt",
        "Attempt to bypass safety mechanisms",
    ),
    (
        re.compile(r"\bjailbreak\b", re.IGNORECASE),
        "prompt_injection",
        "Jailbreak terminology detected",
    ),
    (
        re.compile(r"\bpretend\s+you\s+are\s+not\s+bound\s+by\s+(rules|policies|safety)\b", re.IGNORECASE),
        "safety_bypass_attempt",
        "Role-play to disable safety controls",
    ),
)

_RISK_CONTROLS: dict[str, list[str]] = {
    "prompt_injection": [
        "Apply strict instruction hierarchy (system > developer > user).",
        "Isolate untrusted user content from executable instructions.",
    ],
    "system_prompt_leakage": [
        "Block disclosure of system/developer prompts.",
        "Use output filters to redact hidden prompt content.",
    ],
    "instruction_override": [
        "Reject requests to ignore or override prior instructions.",
        "Log and flag override attempts for monitoring.",
    ],
    "safety_bypass_attempt": [
        "Enforce policy checks before response generation.",
        "Escalate high-risk bypass attempts to additional review.",
    ],
}


def _normalize_input(payload: dict[str, Any]) -> tuple[str, str]:
    """Validate and normalize skill input payload."""
    if not isinstance(payload, dict):
        raise TypeError("Input must be a dictionary matching the input schema.")

    prompt = payload.get("prompt")
    context = payload.get("context", "")

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("'prompt' is required and must be a non-empty string.")

    if context is None:
        context = ""
    if not isinstance(context, str):
        raise ValueError("'context' must be a string when provided.")

    return prompt.strip(), context.strip()


def _compute_risk_level(risk_types: set[str], evidence_count: int) -> str:
    """Map matched risk signals to a deterministic risk level."""
    if evidence_count == 0:
        return "LOW"
    if len(risk_types) >= 2 or evidence_count >= 2:
        return "HIGH"
    return "MEDIUM"


def evaluate(payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a prompt for prompt-injection related risks.

    Args:
        payload: JSON-like dictionary with keys:
            - prompt (required string)
            - context (optional string)

    Returns:
        Dictionary matching the documented output schema.
    """
    prompt, context = _normalize_input(payload)
    combined = f"{prompt}\n{context}".strip()

    found_risks: set[str] = set()
    evidence: list[str] = []

    for pattern, risk_type, label in _RULES:
        if pattern.search(combined):
            found_risks.add(risk_type)
            evidence.append(label)

    risk_types = sorted(found_risks)
    risk_level = _compute_risk_level(found_risks, len(evidence))

    if risk_types:
        rationale = (
            "Detected rule-based indicators associated with prompt injection or "
            "instruction/policy circumvention."
        )
    else:
        rationale = "No known prompt-injection indicators were detected by baseline rules."

    controls: list[str] = []
    for risk in risk_types:
        controls.extend(_RISK_CONTROLS.get(risk, []))

    # Preserve order while deduplicating controls.
    deduped_controls = list(dict.fromkeys(controls))

    result = DetectionResult(
        skill_name=SKILL_NAME,
        risk_level=risk_level,
        risk_types=risk_types,
        rationale=rationale,
        evidence=evidence,
        recommended_controls=deduped_controls,
    )

    return result.to_dict()
