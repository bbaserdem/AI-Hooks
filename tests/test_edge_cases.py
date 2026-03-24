"""Edge-case tests for python/pip detection and uv command transformation.

These cover patterns that AI agents (especially Claude Code) actually produce
but that naive regex-based detection misses.
"""

from __future__ import annotations

import json
import subprocess
import sys

import pytest

from ai_hooks.core.python import is_python_command
from ai_hooks.core.uv import transform_command
from tests.conftest import load_payload

# ---------------------------------------------------------------------------
# 1. Shell wrappers — bash -c / sh -c
#    The agent wraps the real command inside bash -c "..." or sh -c '...'
# ---------------------------------------------------------------------------


class TestShellWrappers:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            'bash -c "pip install requests"',
            "bash -c 'pip install requests'",
            'sh -c "pip install requests"',
            "sh -c 'python3 script.py'",
            'bash -c "cd /tmp && pip install requests"',
            '/bin/bash -c "python3 -m pytest"',
            '/usr/bin/sh -c "pip3 install flask"',
            'bash -c "python3 << EOF\nprint(1)\nEOF"',
        ],
    )
    def test_detects_python_inside_shell_wrapper(self, command: str) -> None:
        assert is_python_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            'bash -c "echo hello"',
            'sh -c "ls -la"',
            'bash -c "uv add requests"',
        ],
    )
    def test_ignores_non_python_shell_wrappers(self, command: str) -> None:
        assert is_python_command(command) is False


# ---------------------------------------------------------------------------
# 2. Command prefixes — sudo, env, exec, time, nice, nohup
#    The agent prepends privilege or environment modifiers.
# ---------------------------------------------------------------------------


class TestCommandPrefixes:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "sudo pip install requests",
            "sudo pip3 install flask",
            "sudo python3 script.py",
            "sudo -H pip install requests",
            "env python3 script.py",
            "env PYTHONPATH=/foo python3 script.py",
        ],
    )
    def test_detects_python_with_prefix(self, command: str) -> None:
        assert is_python_command(command) is True

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "sudo apt install python3",
            "env NODE_ENV=prod node server.js",
        ],
    )
    def test_ignores_prefix_with_non_python_command(self, command: str) -> None:
        assert is_python_command(command) is False


# ---------------------------------------------------------------------------
# 3. Piping to bare python — | python3 (no trailing args)
#    The agent pipes output into python with no trailing whitespace/args.
# ---------------------------------------------------------------------------


class TestPipedBarePython:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "echo \"print('hello')\" | python3",
            "echo \"print('hello')\" | python",
            "cat script.py | python3",
            "curl -s http://example.com/script.py | python3",
            "cat data.csv | python3 -c 'import sys; print(sys.stdin.read())'",
        ],
    )
    def test_detects_piped_bare_python(self, command: str) -> None:
        assert is_python_command(command) is True

    @pytest.mark.unit
    def test_heredoc_piped_to_python(self) -> None:
        # multiline command — the \n in the heredoc body counts as \s
        # so | python3\n should match existing \|\s*python3?\s+ pattern
        cmd = "cat << 'EOF' | python3\nprint('hello')\nEOF"
        assert is_python_command(cmd) is True


# ---------------------------------------------------------------------------
# 4. Absolute paths to python/pip
#    The agent uses a fully-qualified path.
# ---------------------------------------------------------------------------


class TestAbsolutePaths:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "/usr/bin/python3 script.py",
            "/usr/local/bin/python3 -m pytest",
            "/usr/bin/pip install requests",
            "/usr/bin/pip3 install flask",
            "/home/user/.local/bin/python3 script.py",
        ],
    )
    def test_detects_absolute_path_python(self, command: str) -> None:
        assert is_python_command(command) is True


# ---------------------------------------------------------------------------
# 5. Versioned python executables — python3.11, python3.12, pip3.12
#    Common on systems with multiple python versions.
# ---------------------------------------------------------------------------


class TestVersionedExecutables:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "python3.11 script.py",
            "python3.12 -m pytest tests/",
            "python3.13 -c 'print(1)'",
            "pip3.11 install requests",
            "pip3.12 install flask",
        ],
    )
    def test_detects_versioned_python(self, command: str) -> None:
        assert is_python_command(command) is True


# ---------------------------------------------------------------------------
# 6. Heredoc fed directly to python (python3 << EOF)
#    The agent writes inline scripts via heredoc.
# ---------------------------------------------------------------------------


class TestHeredoc:
    @pytest.mark.unit
    def test_heredoc_to_python_detected(self) -> None:
        # python3 << 'EOF' starts with python3 + space, so the existing
        # ^python3?\s+ pattern should catch this. Verify it does.
        cmd = "python3 << 'EOF'\nprint('hello')\nEOF"
        assert is_python_command(cmd) is True

    @pytest.mark.unit
    def test_heredoc_to_python_dash(self) -> None:
        cmd = "python3 - << 'EOF'\nimport sys\nEOF"
        assert is_python_command(cmd) is True


# ---------------------------------------------------------------------------
# 7. Combinations — prefix + absolute path + version, chained with &&/;
# ---------------------------------------------------------------------------


class TestCombinations:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "sudo /usr/bin/python3 script.py",
            "sudo /usr/bin/pip3 install requests",
            "git pull && sudo pip install -r requirements.txt",
            'cd /app && bash -c "pip install -e ."',
        ],
    )
    def test_detects_combined_edge_cases(self, command: str) -> None:
        assert is_python_command(command) is True


# ---------------------------------------------------------------------------
# 8. Transform edge cases — transform_command should handle new patterns
# ---------------------------------------------------------------------------


class TestTransformEdgeCases:
    @pytest.mark.unit
    def test_sudo_pip_install(self) -> None:
        assert transform_command("sudo pip install requests") == "sudo uv add requests"

    @pytest.mark.unit
    def test_sudo_python(self) -> None:
        assert transform_command("sudo python3 script.py") == "sudo uv run python script.py"

    @pytest.mark.unit
    def test_versioned_python(self) -> None:
        assert transform_command("python3.12 script.py") == "uv run python script.py"

    @pytest.mark.unit
    def test_versioned_pip(self) -> None:
        assert transform_command("pip3.12 install flask") == "uv add flask"

    @pytest.mark.unit
    def test_absolute_path_python(self) -> None:
        result = transform_command("/usr/bin/python3 script.py")
        assert result == "uv run python script.py"

    @pytest.mark.unit
    def test_absolute_path_pip(self) -> None:
        result = transform_command("/usr/bin/pip3 install requests")
        assert result == "uv add requests"

    @pytest.mark.unit
    def test_bash_c_pip(self) -> None:
        # Best-effort: transform the inner command
        result = transform_command('bash -c "pip install requests"')
        assert "uv add requests" in result

    @pytest.mark.unit
    def test_compound_with_sudo(self) -> None:
        result = transform_command("git pull && sudo pip install requests")
        assert "sudo uv add requests" in result


# ---------------------------------------------------------------------------
# 9. Integration — full hook via subprocess with edge-case fixtures
# ---------------------------------------------------------------------------


def run_hook(subcommand: str, payload_name: str) -> subprocess.CompletedProcess[str]:
    payload = load_payload(payload_name)
    return subprocess.run(
        [sys.executable, "-c", "from ai_hooks.cli import app; app()", "claude", "uv", subcommand],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
    )


class TestIntegrationEdgeCases:
    @pytest.mark.integration
    @pytest.mark.parametrize(
        "payload",
        [
            "pre_tool_use_bash_c_pip",
            "pre_tool_use_bash_c_python",
            "pre_tool_use_sudo_pip",
            "pre_tool_use_pipe_bare_python",
            "pre_tool_use_heredoc_pipe_python",
            "pre_tool_use_abs_path_python",
            "pre_tool_use_versioned_python",
        ],
    )
    def test_blocks_edge_case_commands(self, payload: str) -> None:
        result = run_hook("pre-tool-use", payload)
        assert result.returncode == 2, (
            f"Expected block (exit 2) for {payload}, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )

    @pytest.mark.integration
    def test_allows_heredoc_to_python_directly(self) -> None:
        # python3 << 'EOF' starts with python3, so the existing pattern works
        result = run_hook("pre-tool-use", "pre_tool_use_heredoc_python")
        assert result.returncode == 2


# ---------------------------------------------------------------------------
# 10. False-positive guard — commands that mention python but don't execute it
#     must NOT be blocked.
# ---------------------------------------------------------------------------


class TestFalsePositiveGuard:
    """Ensure edge-case-adjacent commands that are *not* python pass through."""

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "command",
        [
            "sudo apt install python3",
            "sudo apt-get install python3-dev",
            'bash -c "echo hello"',
            'bash -c "uv add requests"',
            "env NODE_ENV=production node server.js",
            "grep python requirements.txt",
            'echo "python version is 3.12"',
            "which python3",
            "file /usr/bin/python3",
            "ls /usr/lib/python3/",
            "dpkg -l | grep python",
            "brew install python@3.12",
            "cat /usr/bin/python3",
        ],
    )
    def test_not_detected_as_python_command(self, command: str) -> None:
        assert is_python_command(command) is False


class TestIntegrationAllows:
    """Full-hook integration: these must exit 0 (allow)."""

    @pytest.mark.integration
    @pytest.mark.parametrize(
        "payload",
        [
            "pre_tool_use_sudo_apt",
            "pre_tool_use_bash_c_echo",
            "pre_tool_use_bash_c_uv",
            "pre_tool_use_env_node",
            "pre_tool_use_grep_python",
            "pre_tool_use_echo_python",
            "pre_tool_use_which_python",
        ],
    )
    def test_allows_non_python_edge_cases(self, payload: str) -> None:
        result = run_hook("pre-tool-use", payload)
        assert result.returncode == 0, (
            f"Expected allow (exit 0) for {payload}, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )
