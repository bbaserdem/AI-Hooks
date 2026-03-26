# pre-tool-use

The `pre-tool-use` hook runs **before** the AI agent executes a shell command. It inspects the command and either allows it (exit 0) or blocks it with a suggestion (exit 2).

## Usage

```bash
ai-hooks [--agent=claude|opencode] uv pre-tool-use < payload.json
```

## Flow

```text
stdin (JSON) → parse payload → extract command
                                    │
                          ┌─────────▼──────────┐
                          │ Is it a bash tool?  │──no──→ allow (exit 0)
                          └─────────┬──────────┘
                                   yes
                          ┌─────────▼──────────┐
                          │ Already uses uv?    │──yes─→ allow (exit 0)
                          └─────────┬──────────┘
                                    no
                          ┌─────────▼──────────┐
                          │ Is it a python/pip  │──no──→ allow (exit 0)
                          │ command?            │
                          └─────────┬──────────┘
                                   yes
                          ┌─────────▼──────────┐
                          │ uv available AND    │──no──→ allow (exit 0)
                          │ pyproject.toml?     │
                          └─────────┬──────────┘
                                   yes
                                    │
                              block (exit 2)
                          + suggestion on stderr
```

## Example payloads

**Claude Code:**
```json
{
  "tool_name": "Bash",
  "tool_input": {
    "command": "pip install requests"
  }
}
```

**OpenCode:**
```json
{
  "tool": "shell",
  "args": {
    "command": "pip install requests"
  }
}
```

## Stderr output (on block)

```
This project uses UV for Python management. Try: uv add requests
```
