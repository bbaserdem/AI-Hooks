# UV — Python Package Management

The `uv` hook enforces [uv](https://docs.astral.sh/uv/) usage in Python projects. It prevents AI agents from using `pip`, `pip3`, or raw `python` commands when a project is managed by uv.

## What it catches

The hook detects Python/pip invocations across a wide range of patterns:

| Pattern | Example | Suggestion |
|---------|---------|------------|
| Direct pip | `pip install requests` | `uv add requests` |
| Direct python | `python3 script.py` | `uv run python script.py` |
| pip subcommands | `pip freeze` | `uv pip freeze` |
| Shell wrappers | `bash -c "pip install flask"` | `bash -c "uv add flask"` |
| sudo prefix | `sudo pip install requests` | `sudo uv add requests` |
| Absolute paths | `/usr/bin/python3 script.py` | `uv run python script.py` |
| Versioned | `python3.12 script.py` | `uv run python script.py` |
| Piped | `cat script.py \| python3` | *(blocked with generic message)* |
| Compound | `cd /tmp && pip install x` | `cd /tmp && uv add x` |

## What it allows through

- Commands already using `uv` (`uv add`, `uv run python`, etc.)
- Non-shell tools (file reads, edits, etc.)
- Non-Python commands (`git`, `docker`, `npm`, etc.)
- Commands that *mention* python but don't *execute* it (`grep python`, `which python3`, `sudo apt install python3`)

## Conditions for blocking

The hook only blocks when **all** of these are true:

1. The tool is a shell/bash execution
2. The command invokes `python` or `pip` (directly or indirectly)
3. `uv` is available in `PATH`
4. The working directory contains a `pyproject.toml`

If any condition is false, the command is allowed through.
