"""Tests for ai_hooks.core.uv — uv detection and command transformation."""

from pathlib import Path
from unittest.mock import patch

import pytest

from ai_hooks.core.uv import is_uv_available, is_uv_command, is_uv_project, transform_command


class TestIsUvAvailable:
    @pytest.mark.unit
    def test_available_when_in_path(self) -> None:
        with patch("ai_hooks.core.uv.shutil.which", return_value="/usr/bin/uv"):
            assert is_uv_available() is True

    @pytest.mark.unit
    def test_unavailable_when_not_in_path(self) -> None:
        with patch("ai_hooks.core.uv.shutil.which", return_value=None):
            assert is_uv_available() is False


class TestIsUvProject:
    @pytest.mark.unit
    def test_true_when_pyproject_exists(self, tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").touch()
        assert is_uv_project(tmp_path) is True

    @pytest.mark.unit
    def test_false_when_no_pyproject(self, tmp_path: Path) -> None:
        assert is_uv_project(tmp_path) is False


class TestIsUvCommand:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "uv add requests",
            "uv run python script.py",
            "uv pip install foo",
            "  uv sync",
        ],
    )
    def test_detects_uv_commands(self, command: str) -> None:
        assert is_uv_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "pip install requests",
            "python script.py",
            "echo uv is great",
        ],
    )
    def test_rejects_non_uv_commands(self, command: str) -> None:
        assert is_uv_command(command) is False


class TestTransformCommand:
    @pytest.mark.unit
    def test_python_to_uv_run(self) -> None:
        assert transform_command("python script.py") == "uv run python script.py"

    @pytest.mark.unit
    def test_python3_to_uv_run(self) -> None:
        assert transform_command("python3 script.py") == "uv run python script.py"

    @pytest.mark.unit
    def test_pip_install_to_uv_add(self) -> None:
        assert transform_command("pip install requests") == "uv add requests"

    @pytest.mark.unit
    def test_pip3_install_to_uv_add(self) -> None:
        assert transform_command("pip3 install flask sqlalchemy") == "uv add flask sqlalchemy"

    @pytest.mark.unit
    def test_pip_other_to_uv_pip(self) -> None:
        assert transform_command("pip freeze") == "uv pip freeze"

    @pytest.mark.unit
    def test_compound_command(self) -> None:
        result = transform_command("cd /tmp && pip install requests && python main.py")
        assert result == "cd /tmp && uv add requests && uv run python main.py"

    @pytest.mark.unit
    def test_compound_preserves_non_python_parts(self) -> None:
        result = transform_command("git pull && pip install requests")
        assert result == "git pull && uv add requests"

    @pytest.mark.unit
    def test_passthrough_unknown_command(self) -> None:
        assert transform_command("some-tool run") == "some-tool run"
