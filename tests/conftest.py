"""Shared fixtures for ai-hooks tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets" / "claude"


@pytest.fixture
def assets_dir() -> Path:
    return ASSETS_DIR


def load_payload(name: str) -> dict[str, Any]:
    """Load a JSON fixture by filename (without .json extension)."""
    path = ASSETS_DIR / f"{name}.json"
    return json.loads(path.read_text())
