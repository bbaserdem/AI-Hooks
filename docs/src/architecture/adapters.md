# Agent Adapters

The adapter system lets ai-hooks work with any AI coding tool without duplicating hook logic. Each agent is described by an `AgentConfig` — a frozen dataclass that maps field names and tool identifiers.

## AgentConfig

```python
@dataclass(frozen=True)
class AgentConfig:
    name: str                        # "claude", "opencode"
    bash_tool_names: frozenset[str]  # {"Bash", "Run"} or {"shell"}
    tool_name_field: str             # "tool_name" or "tool"
    tool_input_field: str            # "tool_input" or "args"
    message_field: str               # "message"
```

## Current agents

| Agent | `bash_tool_names` | `tool_name_field` | `tool_input_field` |
|-------|-------------------|-------------------|--------------------|
| Claude | `Bash`, `Run` | `tool_name` | `tool_input` |
| OpenCode | `shell` | `tool` | `args` |

## How HookInput uses it

`HookInput` reads JSON fields dynamically based on the agent config:

```python
@dataclass(frozen=True)
class HookInput:
    raw: dict[str, Any]
    agent: AgentConfig

    @property
    def tool_name(self) -> str:
        return self.raw.get(self.agent.tool_name_field, "")

    @property
    def is_bash_tool(self) -> bool:
        return self.tool_name in self.agent.bash_tool_names
```

The same `HookInput` class handles all agents — no subclassing needed.

## CLI integration

The `--agent` flag on the CLI resolves to an `AgentConfig` via the registry:

```python
AGENTS: dict[str, AgentConfig] = {
    "claude": CLAUDE,
    "opencode": OPENCODE,
}
```

Hook functions receive the config as a parameter:

```python
def pre_tool_use(agent: AgentConfig) -> None:
    data = hook_io.read_hook_input(agent)
    if not data.is_bash_tool:
        hook_io.allow()
    # ... same logic regardless of agent
```
