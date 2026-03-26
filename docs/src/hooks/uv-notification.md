# notification

The `notification` hook runs when the AI agent produces a message. It scans the message for Python-related keywords and prints a reminder to stderr.

## Usage

```bash
ai-hooks [--agent=claude|opencode] uv notification < payload.json
```

## Behavior

The hook checks the `message` field for these keywords (case-insensitive):

- `python`
- `pip`
- `install`
- `package`
- `dependency`

If any keyword is found, a reminder is printed to stderr. The hook always exits 0 — it never blocks.

## Context-sensitive suggestions

The reminder adapts based on the message content:

| Message contains | Additional suggestion |
|------------------|-----------------------|
| "install" | `To add packages: uv add <package_name>` |
| "python" + "run" | `To run Python: uv run python or uv run script.py` |

## Example

**Input:**
```json
{
  "message": "I need to install the requests package for HTTP calls"
}
```

**Stderr output:**
```
Reminder: Use UV commands (uv run, uv add) instead of pip/python directly.
   To add packages: uv add <package_name>
```
