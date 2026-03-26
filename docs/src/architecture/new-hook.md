# Adding a New Hook

This guide walks through adding a hypothetical `nix` hook that enforces `nix develop` over manual environment setup.

## 1. Add core detection logic

Create `src/ai_hooks/core/nix.py`:

```python
"""Nix-specific detection and command transformation."""

import shutil

def is_nix_available() -> bool:
    return shutil.which("nix") is not None

def is_nix_project(root=None) -> bool:
    root = root or Path.cwd()
    return (root / "flake.nix").exists()

def is_nix_command(command: str) -> bool:
    return command.strip().startswith("nix ")
```

## 2. Create the hook implementation

Create `src/ai_hooks/hooks/nix.py`:

```python
"""Hook implementations for enforcing nix usage."""

from ai_hooks.core import hook_io
from ai_hooks.core.agents import AgentConfig

def pre_tool_use(agent: AgentConfig) -> None:
    try:
        data = hook_io.read_hook_input(agent)
        if not data.is_bash_tool:
            hook_io.allow()
        # ... detection and blocking logic
        hook_io.allow()
    except Exception as e:
        print(f"Hook error (allowing): {e!s}", file=sys.stderr)
        hook_io.allow()
```

## 3. Register the CLI command

In `src/ai_hooks/cli.py`:

```python
nix_app = typer.Typer(name="nix", help="Enforce nix usage.", no_args_is_help=True)

@nix_app.command("pre-tool-use")
def nix_pre_tool_use(ctx: typer.Context) -> None:
    from ai_hooks.hooks.nix import pre_tool_use
    pre_tool_use(ctx.obj["agent"])

app.add_typer(nix_app)
```

Now it's available as `ai-hooks nix pre-tool-use`.

## 4. Add test fixtures

Create JSON payloads in `assets/claude/` and `assets/opencode/` for the new hook, then write tests following the pattern in `tests/test_hooks_uv.py`.

## 5. Update documentation

Add a new page under `docs/src/hooks/` and update `SUMMARY.md`.
