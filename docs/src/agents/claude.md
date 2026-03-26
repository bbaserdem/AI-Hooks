# Claude Code

[Claude Code](https://docs.anthropic.com/en/docs/claude-code) supports hooks natively. No bridge layer is needed — ai-hooks is invoked directly as a subprocess.

## Configuration

Add to `~/.claude/settings.json` (global) or `.claude/settings.json` (project):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Run",
        "hooks": ["ai-hooks uv pre-tool-use"]
      }
    ],
    "Notification": [
      {
        "matcher": "",
        "hooks": ["ai-hooks uv notification"]
      }
    ]
  }
}
```

## How it works

1. Claude Code is about to execute a tool (e.g. `Bash`)
2. It writes a JSON payload to the hook's stdin:
   ```json
   {
     "tool_name": "Bash",
     "tool_input": {
       "command": "pip install requests"
     }
   }
   ```
3. ai-hooks reads the payload, checks the command, and exits:
   - **Exit 0** — Claude proceeds with the command
   - **Exit 2** — Claude blocks the command and shows the stderr message to the user

## Payload format

| Field | Type | Description |
|-------|------|-------------|
| `tool_name` | string | Tool being invoked (`Bash`, `Run`, `Read`, etc.) |
| `tool_input` | object | Tool arguments (for Bash: `{"command": "..."}`) |
| `message` | string | Notification message text (for notification hooks) |

## No `--agent` flag needed

Claude is the default agent, so these are equivalent:

```bash
ai-hooks uv pre-tool-use
ai-hooks --agent=claude uv pre-tool-use
```
