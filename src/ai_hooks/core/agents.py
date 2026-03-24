"""Agent-specific configuration for different AI coding tools."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AgentConfig:
    """Describes how a specific AI agent formats hook payloads."""

    name: str
    bash_tool_names: frozenset[str]
    tool_name_field: str
    tool_input_field: str
    message_field: str


CLAUDE = AgentConfig(
    name="claude",
    bash_tool_names=frozenset({"Bash", "Run"}),
    tool_name_field="tool_name",
    tool_input_field="tool_input",
    message_field="message",
)

OPENCODE = AgentConfig(
    name="opencode",
    bash_tool_names=frozenset({"shell"}),
    tool_name_field="tool",
    tool_input_field="args",
    message_field="message",
)

AGENTS: dict[str, AgentConfig] = {
    "claude": CLAUDE,
    "opencode": OPENCODE,
}


def get_agent(name: str) -> AgentConfig:
    """Look up an agent config by name, raising ValueError for unknown agents."""
    try:
        return AGENTS[name]
    except KeyError:
        valid = ", ".join(sorted(AGENTS))
        msg = f"Unknown agent {name!r}. Valid agents: {valid}"
        raise ValueError(msg) from None
