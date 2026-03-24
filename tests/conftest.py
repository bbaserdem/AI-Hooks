"""Shared fixtures for ai-hooks tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from ai_hooks.core.agents import CLAUDE, OPENCODE, AgentConfig

ASSETS_ROOT = Path(__file__).resolve().parent.parent / "assets"


@pytest.fixture
def assets_dir() -> Path:
    return ASSETS_ROOT / "claude"


@pytest.fixture
def claude_agent() -> AgentConfig:
    return CLAUDE


@pytest.fixture
def opencode_agent() -> AgentConfig:
    return OPENCODE


def load_payload(name: str, agent: str = "claude") -> dict[str, Any]:
    """Load a JSON fixture by filename (without .json extension)."""
    path = ASSETS_ROOT / agent / f"{name}.json"
    return json.loads(path.read_text())
