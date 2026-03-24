"""Common I/O for hooks — read JSON from stdin, structured exit."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from typing import Any

from ai_hooks.core.agents import AgentConfig


@dataclass(frozen=True)
class HookInput:
    """Parsed hook payload, agent-aware."""

    raw: dict[str, Any]
    agent: AgentConfig

    @property
    def tool_name(self) -> str:
        return self.raw.get(self.agent.tool_name_field, "")

    @property
    def tool_input(self) -> dict[str, Any]:
        return self.raw.get(self.agent.tool_input_field, {})

    @property
    def command(self) -> str:
        return self.tool_input.get("command", "")

    @property
    def message(self) -> str:
        return self.raw.get(self.agent.message_field, "")

    @property
    def is_bash_tool(self) -> bool:
        return self.tool_name in self.agent.bash_tool_names


def read_hook_input(agent: AgentConfig) -> HookInput:
    """Read and parse JSON from stdin."""
    return HookInput(raw=json.loads(sys.stdin.read()), agent=agent)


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
