"""Minimal MCP-style JSON-RPC server exposing ai-risk-skills tools.

Protocol notes:
- Reads line-delimited JSON-RPC-ish requests from stdin.
- Supports methods: list_tools, call_tool.
- Writes JSON responses to stdout.
"""

from __future__ import annotations

import json
import sys
from typing import Any

from ai_risk_skills.registry import get_skill

TOOLS = [
    {
        "name": "advanced_ai_risk_assessor",
        "description": "Composite risk assessor mapped to NIST AI RMF, OWASP LLM Top 10, and Zero Trust controls.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "prompt_injection_detector",
        "description": "Detect prompt injection and instruction override attempts.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "hallucination_risk_detector",
        "description": "Detect hallucination risk cues in prompt/context.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "data_leakage_detector",
        "description": "Detect potential sensitive data leakage and exfiltration intent.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "ai_usecase_risk_classifier",
        "description": "Classify business/use-case criticality risk.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "model_bias_detector",
        "description": "Detect potential bias and fairness risk indicators.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "identity_verification_detector",
        "description": "Detect identity-verification bypass and impersonation attempts.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "least_privilege_detector",
        "description": "Detect over-privileged access and RBAC bypass requests.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
    {
        "name": "trust_boundary_detector",
        "description": "Detect cross-tenant and segmentation-boundary violations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "context": {"type": "string"}
            },
            "required": ["prompt"]
        },
    },
]


def _respond(result: dict[str, Any], request_id: Any = None) -> None:
    response = {"jsonrpc": "2.0", "id": request_id, "result": result}
    sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _error(message: str, request_id: Any = None) -> None:
    response = {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {"code": -32000, "message": message},
    }
    sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_request(request: dict[str, Any]) -> None:
    """Handle a single incoming request."""
    method = request.get("method")
    request_id = request.get("id")

    try:
        if method == "list_tools":
            _respond({"tools": TOOLS}, request_id)
            return

        if method == "call_tool":
            params = request.get("params", {})
            name = params.get("name")
            arguments = params.get("arguments", {})
            evaluator = get_skill(str(name))
            _respond(evaluator(arguments), request_id)
            return

        _error(f"Unsupported method: {method}", request_id)
    except Exception as exc:  # noqa: BLE001
        _error(str(exc), request_id)


def run() -> None:
    """Run server loop on stdin/stdout."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            if not isinstance(request, dict):
                raise ValueError("Request must be a JSON object.")
            handle_request(request)
        except Exception as exc:  # noqa: BLE001
            _error(f"Invalid request: {exc}")


if __name__ == "__main__":
    run()
