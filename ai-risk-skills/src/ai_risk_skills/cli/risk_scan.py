"""CLI for running deterministic AI risk scans."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from ai_risk_skills.registry import get_skill, list_skills


def _load_input(path: str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Input JSON must be an object.")
    return data


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(prog="risk-scan", description="Run AI risk skill scan")
    parser.add_argument("--skill", help="Skill name, e.g. prompt_injection")
    parser.add_argument("--input", help="Path to input JSON file")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    parser.add_argument("--list-skills", action="store_true", help="List available skill aliases")
    return parser


def main() -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args()

    if args.list_skills:
        print("\n".join(list_skills()))
        return 0

    if not args.skill or not args.input:
        parser.error("--skill and --input are required unless --list-skills is used.")

    evaluator = get_skill(args.skill)
    payload = _load_input(args.input)
    result = evaluator(payload)

    if args.pretty:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
