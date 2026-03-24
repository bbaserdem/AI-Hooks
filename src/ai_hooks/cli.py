"""CLI entrypoint: ai-hooks."""

from typing import Annotated

import typer

from ai_hooks.core.agents import get_agent

app = typer.Typer(
    name="ai-hooks",
    help="Executable hooks for AI coding tools.",
    no_args_is_help=True,
)

uv_app = typer.Typer(
    name="uv",
    help="Enforce uv usage in Python projects.",
    no_args_is_help=True,
)


@app.callback()
def main(
    ctx: typer.Context,
    agent: Annotated[str, typer.Option("--agent", "-a", help="AI agent backend.")] = "claude",
) -> None:
    """Executable hooks for AI coding tools."""
    ctx.ensure_object(dict)
    ctx.obj["agent"] = get_agent(agent)


@uv_app.command("notification")
def uv_notification(ctx: typer.Context) -> None:
    """Notification hook — remind about uv when Python activity is detected."""
    from ai_hooks.hooks.uv import notification

    notification(ctx.obj["agent"])


@uv_app.command("pre-tool-use")
def uv_pre_tool_use(ctx: typer.Context) -> None:
    """Pre-tool-use hook — block python/pip commands, suggest uv equivalents."""
    from ai_hooks.hooks.uv import pre_tool_use

    pre_tool_use(ctx.obj["agent"])


app.add_typer(uv_app)
