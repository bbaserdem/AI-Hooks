"""CLI entrypoint: ai-hooks."""

import typer

app = typer.Typer(
    name="ai-hooks",
    help="Executable hooks for AI coding tools.",
    no_args_is_help=True,
)

claude_app = typer.Typer(
    name="claude",
    help="Hooks for Claude Code.",
    no_args_is_help=True,
)

uv_app = typer.Typer(
    name="uv",
    help="Enforce uv usage in Python projects.",
    no_args_is_help=True,
)


@uv_app.command("notification")
def uv_notification() -> None:
    """Notification hook — remind about uv when Python activity is detected."""
    from ai_hooks.claude.uv import notification

    notification()


@uv_app.command("pre-tool-use")
def uv_pre_tool_use() -> None:
    """Pre-tool-use hook — block python/pip commands, suggest uv equivalents."""
    from ai_hooks.claude.uv import pre_tool_use

    pre_tool_use()


claude_app.add_typer(uv_app)
app.add_typer(claude_app)
