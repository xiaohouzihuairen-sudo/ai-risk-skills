"""Utilities for loading static AI risk knowledge packs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_KNOWLEDGE_CACHE: dict[str, Any] | None = None


def load_framework_knowledge() -> dict[str, Any]:
    """Load and cache advanced framework mappings from JSON."""
    global _KNOWLEDGE_CACHE
    if _KNOWLEDGE_CACHE is not None:
        return _KNOWLEDGE_CACHE

    path = Path(__file__).resolve().parent.parent / "knowledge" / "framework_mappings.json"
    _KNOWLEDGE_CACHE = json.loads(path.read_text(encoding="utf-8"))
    return _KNOWLEDGE_CACHE
