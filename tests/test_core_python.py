"""Tests for ai_hooks.core.python — command detection and keyword matching."""

import pytest

from ai_hooks.core.python import has_python_keywords, is_python_command, is_skippable_command


class TestIsPythonCommand:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "python script.py",
            "python3 script.py",
            "python -m pytest",
            "python",
            "pip install requests",
            "pip3 install flask",
            "pip freeze",
        ],
    )
    def test_detects_direct_python_commands(self, command: str) -> None:
        assert is_python_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "cat data.json | python process.py",
            "echo hello | pip install foo",
        ],
    )
    def test_detects_piped_python_commands(self, command: str) -> None:
        assert is_python_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "cd /tmp && python main.py",
            "git pull && pip install -r requirements.txt",
        ],
    )
    def test_detects_chained_python_commands(self, command: str) -> None:
        assert is_python_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "ls; python script.py",
        ],
    )
    def test_detects_semicolon_python_commands(self, command: str) -> None:
        assert is_python_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "git status",
            "uv run python script.py",
            "uv add requests",
            "docker build .",
            "echo python",
            "grep python file.txt",
            "ls -la",
            "",
        ],
    )
    def test_rejects_non_python_commands(self, command: str) -> None:
        assert is_python_command(command) is False


class TestIsSkippableCommand:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "git status",
            "ls -la",
            "docker build .",
            "npm install",
            "cargo build",
            "brew install something",
            "kubectl get pods",
        ],
    )
    def test_skips_non_python_commands(self, command: str) -> None:
        assert is_skippable_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "python script.py",
            "pip install requests",
            "uv add requests",
            "some-custom-tool run",
        ],
    )
    def test_does_not_skip_python_or_unknown_commands(self, command: str) -> None:
        assert is_skippable_command(command) is False

    @pytest.mark.unit
    def test_strips_leading_whitespace(self) -> None:
        assert is_skippable_command("  git status") is True


class TestHasPythonKeywords:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "text",
        [
            "I need to install the requests package",
            "Let me run python to check",
            "Adding a pip dependency",
            "This package needs updating",
        ],
    )
    def test_detects_python_keywords(self, text: str) -> None:
        assert has_python_keywords(text) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "text",
        [
            "I'll update the README",
            "Let me check the git log",
            "Building the docker image",
            "",
        ],
    )
    def test_rejects_non_python_text(self, text: str) -> None:
        assert has_python_keywords(text) is False

    @pytest.mark.unit
    def test_case_insensitive(self) -> None:
        assert has_python_keywords("PYTHON is great") is True
        assert has_python_keywords("PIP install") is True
