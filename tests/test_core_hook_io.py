"""Tests for ai_hooks.core.hook_io — HookInput parsing and exit helpers."""

import json

import pytest

from ai_hooks.core.agents import AgentConfig
from ai_hooks.core.hook_io import HookInput, allow, block, notify


class TestHookInputClaude:
    @pytest.mark.unit
    def test_tool_name(self, claude_agent: AgentConfig) -> None:
        data = HookInput(
            raw={"tool_name": "Bash", "tool_input": {"command": "ls"}}, agent=claude_agent
        )
        assert data.tool_name == "Bash"

    @pytest.mark.unit
    def test_tool_name_default(self, claude_agent: AgentConfig) -> None:
        data = HookInput(raw={}, agent=claude_agent)
        assert data.tool_name == ""

    @pytest.mark.unit
    def test_command(self, claude_agent: AgentConfig) -> None:
        data = HookInput(
            raw={"tool_name": "Bash", "tool_input": {"command": "pip install x"}},
            agent=claude_agent,
        )
        assert data.command == "pip install x"

    @pytest.mark.unit
    def test_command_default(self, claude_agent: AgentConfig) -> None:
        data = HookInput(raw={"tool_name": "Bash", "tool_input": {}}, agent=claude_agent)
        assert data.command == ""

    @pytest.mark.unit
    def test_message(self, claude_agent: AgentConfig) -> None:
        data = HookInput(raw={"message": "hello"}, agent=claude_agent)
        assert data.message == "hello"

    @pytest.mark.unit
    def test_is_bash_tool(self, claude_agent: AgentConfig) -> None:
        data = HookInput(raw={"tool_name": "Bash", "tool_input": {}}, agent=claude_agent)
        assert data.is_bash_tool is True

    @pytest.mark.unit
    def test_is_not_bash_tool(self, claude_agent: AgentConfig) -> None:
        data = HookInput(raw={"tool_name": "Read", "tool_input": {}}, agent=claude_agent)
        assert data.is_bash_tool is False

    @pytest.mark.unit
    def test_from_fixture(self, assets_dir: "Path", claude_agent: AgentConfig) -> None:  # noqa: F821
        payload = json.loads((assets_dir / "pre_tool_use_pip_install.json").read_text())
        data = HookInput(raw=payload, agent=claude_agent)
        assert data.tool_name == "Bash"
        assert data.command == "pip install requests"


class TestHookInputOpencode:
    @pytest.mark.unit
    def test_tool_name(self, opencode_agent: AgentConfig) -> None:
        data = HookInput(raw={"tool": "shell", "args": {"command": "ls"}}, agent=opencode_agent)
        assert data.tool_name == "shell"

    @pytest.mark.unit
    def test_command(self, opencode_agent: AgentConfig) -> None:
        data = HookInput(
            raw={"tool": "shell", "args": {"command": "pip install x"}},
            agent=opencode_agent,
        )
        assert data.command == "pip install x"

    @pytest.mark.unit
    def test_is_bash_tool(self, opencode_agent: AgentConfig) -> None:
        data = HookInput(raw={"tool": "shell", "args": {}}, agent=opencode_agent)
        assert data.is_bash_tool is True

    @pytest.mark.unit
    def test_is_not_bash_tool(self, opencode_agent: AgentConfig) -> None:
        data = HookInput(raw={"tool": "file_read", "args": {}}, agent=opencode_agent)
        assert data.is_bash_tool is False


class TestExitHelpers:
    @pytest.mark.unit
    def test_allow_exits_zero(self) -> None:
        with pytest.raises(SystemExit) as exc_info:
            allow()
        assert exc_info.value.code == 0

    @pytest.mark.unit
    def test_block_exits_two(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            block("not allowed")
        assert exc_info.value.code == 2
        assert "not allowed" in capsys.readouterr().err

    @pytest.mark.unit
    def test_notify_does_not_exit(self, capsys: pytest.CaptureFixture[str]) -> None:
        notify("heads up")
        assert "heads up" in capsys.readouterr().err
