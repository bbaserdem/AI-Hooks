"""Common I/O for Claude Code hooks — read JSON from stdin, structured exit."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class HookInput:
    """Parsed hook payload from Claude Code."""

    raw: dict[str, Any]

    @property
    def tool_name(self) -> str:
        return self.raw.get("tool_name", "")

    @property
    def tool_input(self) -> dict[str, Any]:
        return self.raw.get("tool_input", {})

    @property
    def command(self) -> str:
        return self.tool_input.get("command", "")

    @property
    def message(self) -> str:
        return self.raw.get("message", "")


def read_hook_input() -> HookInput:
    """Read and parse JSON from stdin."""
    return HookInput(raw=json.loads(sys.stdin.read()))


def allow() -> None:
    """Exit allowing the tool to proceed."""
    sys.exit(0)


def block(reason: str) -> None:
    """Exit blocking the tool, printing reason to stderr."""
    print(reason, file=sys.stderr)
    sys.exit(2)


def notify(message: str) -> None:
    """Print an informational message to stderr (non-blocking)."""
    print(message, file=sys.stderr)
