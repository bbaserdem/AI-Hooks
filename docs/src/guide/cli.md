# CLI Reference

## Global Options

```
ai-hooks [OPTIONS] COMMAND [ARGS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--agent` | `-a` | `claude` | AI agent backend (`claude`, `opencode`) |
| `--help` | | | Show help and exit |

The `--agent` flag controls how the JSON payload from stdin is parsed. Each agent sends tool invocations in a different format; the flag selects the right adapter.

## Commands

### `ai-hooks uv pre-tool-use`

Pre-tool-use hook for enforcing uv in Python projects.

Reads a JSON payload from **stdin** describing a tool invocation. If the command uses `pip` or `python` directly and the project has `uv` available, it **blocks** the command (exit code 2) and prints a suggestion to stderr.

```bash
# Claude format (default)
echo '{"tool_name":"Bash","tool_input":{"command":"pip install requests"}}' \
  | ai-hooks uv pre-tool-use

# OpenCode format
echo '{"tool":"shell","args":{"command":"pip install requests"}}' \
  | ai-hooks --agent=opencode uv pre-tool-use
```

**Exit codes:**
- `0` — allow the command
- `2` — block the command (reason printed to stderr)

### `ai-hooks uv notification`

Notification hook that reminds the agent about uv when Python-related activity is detected.

```bash
echo '{"message":"I need to install the requests package"}' \
  | ai-hooks uv notification
```

**Exit codes:**
- `0` — always (notifications don't block)

Reminder text is printed to **stderr** when Python keywords are detected in the message.
