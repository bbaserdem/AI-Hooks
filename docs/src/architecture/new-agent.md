# Adding a New Agent

To support a new AI coding tool, you only need to add an `AgentConfig` entry. No hook code changes required.

## 1. Define the agent config

In `src/ai_hooks/core/agents.py`, add a new config:

```python
CURSOR = AgentConfig(
    name="cursor",
    bash_tool_names=frozenset({"terminal"}),
    tool_name_field="tool",
    tool_input_field="input",
    message_field="content",
)
```

## 2. Register it

Add to the `AGENTS` dict in the same file:

```python
AGENTS: dict[str, AgentConfig] = {
    "claude": CLAUDE,
    "opencode": OPENCODE,
    "cursor": CURSOR,
}
```

Now `ai-hooks --agent=cursor uv pre-tool-use` works.

## 3. Determine the field mapping

You need to know:

| Question | Maps to |
|----------|---------|
| What JSON field holds the tool name? | `tool_name_field` |
| What JSON field holds the tool arguments? | `tool_input_field` |
| Which tools execute shell commands? | `bash_tool_names` |
| What JSON field holds notification messages? | `message_field` |

Check the agent's hook/plugin documentation for the payload schema.

## 4. Add test fixtures

Create an `assets/<agent>/` directory with JSON payloads matching the agent's format. Add integration tests that use `--agent=<name>`.

## 5. Write integration documentation

Add a page at `docs/src/agents/<agent>.md` describing how to connect ai-hooks to the agent (e.g. config file, bridge plugin, etc.).
