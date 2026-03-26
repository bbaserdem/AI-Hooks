# Quick Start

## 1. Install

```bash
uv tool install git+https://github.com/bbaserdem/AI-Hooks.git
```

## 2. Configure your agent

### Claude Code

Add to your `~/.claude/settings.json`:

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

### OpenCode

See the [OpenCode integration guide](../agents/opencode.md) for the TypeScript bridge plugin setup.

## 3. That's it

Now when your AI agent tries to run `pip install requests`, it will be blocked with:

```
This project uses UV for Python management. Try: uv add requests
```

And when it mentions installing Python packages, it'll see a reminder:

```
Reminder: Use UV commands (uv run, uv add) instead of pip/python directly.
```
