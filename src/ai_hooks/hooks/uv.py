"""Hook implementations for enforcing uv usage in Python projects."""

from __future__ import annotations

import sys

from ai_hooks.core import hook_io, python, uv
from ai_hooks.core.agents import AgentConfig


def pre_tool_use(agent: AgentConfig) -> None:
    """Pre-tool-use hook: block python/pip commands when uv is available."""
    try:
        data = hook_io.read_hook_input(agent)

        if not data.is_bash_tool:
            hook_io.allow()

        command = data.command
        if not command:
            hook_io.allow()

        if uv.is_uv_command(command):
            hook_io.allow()

        if not python.is_python_command(command):
            hook_io.allow()

        if uv.is_uv_available() and uv.is_uv_project():
            suggestion = uv.transform_command(command)
            hook_io.block(f"This project uses UV for Python management. Try: {suggestion}")

        hook_io.allow()

    except Exception as e:
        print(f"Hook error (allowing): {e!s}", file=sys.stderr)
        hook_io.allow()


def notification(agent: AgentConfig) -> None:
    """Notification hook: remind about uv when Python activity is detected."""
    try:
        data = hook_io.read_hook_input(agent)
        message = data.message

        if python.has_python_keywords(message):
            reminder = (
                "\n💡 Reminder: Use UV commands (uv run, uv add) instead of pip/python directly."
            )

            if "install" in message.lower():
                reminder += "\n   To add packages: uv add <package_name>"
            if "python" in message.lower() and "run" in message.lower():
                reminder += "\n   To run Python: uv run python or uv run script.py"

            hook_io.notify(reminder)

        hook_io.allow()

    except Exception as e:
        print(f"Notification hook error: {e!s}", file=sys.stderr)
        sys.exit(1)
