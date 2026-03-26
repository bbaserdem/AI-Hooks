# Architecture Overview

```text
src/ai_hooks/
├── cli.py                 # Typer CLI — routes commands, injects agent config
├── core/
│   ├── agents.py          # AgentConfig dataclass + registry
│   ├── hook_io.py         # HookInput (agent-aware), allow/block/notify
│   ├── python.py          # Python/pip command detection (regex patterns)
│   └── uv.py              # uv detection, command transformation
└── hooks/
    └── uv.py              # Hook implementations (agent-agnostic)
```

## Design principles

**Agent-agnostic hooks.** Hook implementations in `hooks/` never reference a specific agent. They receive an `AgentConfig` that tells them how to parse the incoming JSON. The same code handles Claude, OpenCode, or any future agent.

**Detection in core, wiring in hooks.** The `core/` modules are pure functions: "is this a python command?", "transform pip to uv". The `hooks/` modules wire these together with I/O (read stdin, exit with code). This makes the detection logic independently testable.

**Adapters over inheritance.** Instead of subclassing per agent, a frozen `AgentConfig` dataclass maps field names and tool names. Adding a new agent is data, not code.

## Data flow

```text
  Agent (Claude/OpenCode/...)
       │
       │  JSON on stdin
       ▼
  cli.py  ──→  --agent flag selects AgentConfig
       │
       ▼
  hooks/uv.py  ──→  read_hook_input(agent)
       │              parses JSON using agent's field names
       ▼
  core/python.py  ──→  is_python_command(command)
  core/uv.py      ──→  is_uv_available(), transform_command()
       │
       ▼
  hook_io.allow() or hook_io.block(reason)
       │
       │  exit code + stderr
       ▼
  Agent reads result
```
