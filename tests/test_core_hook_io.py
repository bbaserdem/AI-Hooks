"""Tests for ai_hooks.core.hook_io — HookInput parsing and exit helpers."""

import json

import pytest

from ai_hooks.core.hook_io import HookInput, allow, block, notify


class TestHookInput:
    @pytest.mark.unit
    def test_tool_name(self) -> None:
        data = HookInput(raw={"tool_name": "Bash", "tool_input": {"command": "ls"}})
        assert data.tool_name == "Bash"

    @pytest.mark.unit
    def test_tool_name_default(self) -> None:
        data = HookInput(raw={})
        assert data.tool_name == ""

    @pytest.mark.unit
    def test_command(self) -> None:
        data = HookInput(raw={"tool_name": "Bash", "tool_input": {"command": "pip install x"}})
        assert data.command == "pip install x"

    @pytest.mark.unit
    def test_command_default(self) -> None:
        data = HookInput(raw={"tool_name": "Bash", "tool_input": {}})
        assert data.command == ""

    @pytest.mark.unit
    def test_message(self) -> None:
        data = HookInput(raw={"message": "hello"})
        assert data.message == "hello"

    @pytest.mark.unit
    def test_message_default(self) -> None:
        data = HookInput(raw={})
        assert data.message == ""

    @pytest.mark.unit
    def test_from_fixture(self, assets_dir: "Path") -> None:  # noqa: F821
        payload = json.loads((assets_dir / "pre_tool_use_pip_install.json").read_text())
        data = HookInput(raw=payload)
        assert data.tool_name == "Bash"
        assert data.command == "pip install requests"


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
