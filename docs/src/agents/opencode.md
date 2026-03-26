# OpenCode

[OpenCode](https://opencode.ai) uses an in-process TypeScript plugin system. Since ai-hooks is a Python CLI, a thin TypeScript bridge plugin is needed to connect the two.

## Architecture

```text
┌─────────────────────────────────┐
│  OpenCode Plugin (TypeScript)   │
│  tool.execute.before →          │
│    serialize args as JSON       │
│    pipe to ai-hooks CLI         │
│    check exit code              │
│    throw if blocked             │
└──────────────┬──────────────────┘
               │ stdin JSON
┌──────────────▼──────────────────┐
│  ai-hooks --agent=opencode      │
│  (Python CLI)                   │
└─────────────────────────────────┘
```

## Bridge plugin

Create `.opencode/plugins/ai-hooks.ts` in your project:

```typescript
import type { Plugin } from "@opencode-ai/plugin"

interface HookMapping {
  event: string
  command: string
}

// Configure which OpenCode events trigger which ai-hooks commands.
// Add new entries here as you add more hooks — no code changes needed.
const HOOKS: HookMapping[] = [
  { event: "tool.execute.before", command: "ai-hooks --agent=opencode uv pre-tool-use" },
]

export const AiHooksPlugin: Plugin = async ({ $ }) => {
  const hooks: Record<string, any> = {}

  for (const mapping of HOOKS) {
    if (mapping.event === "tool.execute.before") {
      hooks["tool.execute.before"] = async (
        input: { tool: string; sessionID: string; callID: string },
        output: { args: any },
      ) => {
        const payload = JSON.stringify({ tool: input.tool, args: output.args })
        const result = await $`echo ${payload} | ${mapping.command}`.quiet().nothrow()
        if (result.exitCode === 2) {
          throw new Error(result.stderr.toString())
        }
      }
    }
  }

  return hooks
}
```

## Payload format

OpenCode uses different field names than Claude:

| Field | Type | Description |
|-------|------|-------------|
| `tool` | string | Tool being invoked (`shell`, `file_read`, etc.) |
| `args` | object | Tool arguments (for shell: `{"command": "..."}`) |
| `message` | string | Message text (for notification hooks) |

## Usage

Always pass `--agent=opencode` so ai-hooks parses the payload correctly:

```bash
echo '{"tool":"shell","args":{"command":"pip install requests"}}' \
  | ai-hooks --agent=opencode uv pre-tool-use
```

## Making the bridge configurable

The `HOOKS` array in the bridge plugin is the single configuration point. To add a new hook:

```typescript
const HOOKS: HookMapping[] = [
  { event: "tool.execute.before", command: "ai-hooks --agent=opencode uv pre-tool-use" },
  // Add new hooks here:
  { event: "tool.execute.after",  command: "ai-hooks --agent=opencode uv notification" },
]
```

No changes to the bridge logic are needed — just add entries to the array.
