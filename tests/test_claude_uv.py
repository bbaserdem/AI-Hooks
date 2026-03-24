"""Tests for ai_hooks.claude.uv — end-to-end hook behavior using JSON fixtures."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from tests.conftest import load_payload

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets" / "claude"


def run_hook(subcommand: str, payload_name: str) -> subprocess.CompletedProcess[str]:
    """Run a hook subcommand via the CLI, feeding a fixture payload on stdin."""
    payload = load_payload(payload_name)
    return subprocess.run(
        [sys.executable, "-c", "from ai_hooks.cli import app; app()", "claude", "uv", subcommand],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
    )


# ---------------------------------------------------------------------------
# pre-tool-use
# ---------------------------------------------------------------------------


class TestPreToolUseBlocks:
    """Commands that should be blocked (exit 2) in a uv project."""

    @pytest.mark.integration
    @pytest.mark.parametrize(
        ("payload", "expected_fragment"),
        [
            ("pre_tool_use_pip_install", "uv add requests"),
            ("pre_tool_use_pip3_install", "uv add flask sqlalchemy"),
            ("pre_tool_use_python_script", "uv run python script.py --verbose"),
            ("pre_tool_use_python3_script", "uv run python -m pytest tests/"),
            ("pre_tool_use_pip_freeze", "uv pip freeze"),
            ("pre_tool_use_piped_python", "UV for Python management"),
        ],
    )
    def test_blocks_python_commands(self, payload: str, expected_fragment: str) -> None:
        result = run_hook("pre-tool-use", payload)
        assert result.returncode == 2, f"Expected exit 2, got {result.returncode}: {result.stderr}"
        assert expected_fragment in result.stderr

    @pytest.mark.integration
    def test_blocks_compound_command(self) -> None:
        result = run_hook("pre-tool-use", "pre_tool_use_compound")
        assert result.returncode == 2
        assert "uv add requests" in result.stderr
        assert "uv run python main.py" in result.stderr


class TestPreToolUseAllows:
    """Commands that should be allowed (exit 0)."""

    @pytest.mark.integration
    @pytest.mark.parametrize(
        "payload",
        [
            "pre_tool_use_uv_add",
            "pre_tool_use_git",
            "pre_tool_use_docker",
            "pre_tool_use_empty_command",
            "pre_tool_use_read_tool",
        ],
    )
    def test_allows_safe_commands(self, payload: str) -> None:
        result = run_hook("pre-tool-use", payload)
        assert result.returncode == 0, f"Expected exit 0, got {result.returncode}: {result.stderr}"


# ---------------------------------------------------------------------------
# notification
# ---------------------------------------------------------------------------


class TestNotification:
    @pytest.mark.integration
    @pytest.mark.parametrize(
        ("payload", "expected_fragment"),
        [
            ("notification_install", "uv add <package_name>"),
            ("notification_python_run", "uv run python"),
            ("notification_dependency", "UV commands"),
        ],
    )
    def test_emits_reminder(self, payload: str, expected_fragment: str) -> None:
        result = run_hook("notification", payload)
        assert result.returncode == 0
        assert expected_fragment in result.stderr

    @pytest.mark.integration
    def test_silent_on_unrelated_message(self) -> None:
        result = run_hook("notification", "notification_unrelated")
        assert result.returncode == 0
        assert result.stderr == ""
