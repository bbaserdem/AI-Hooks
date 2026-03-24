"""UV-specific detection and command transformation."""

import re
import shutil
from pathlib import Path

# Detect python/pip (including versioned) as a word boundary match
_HAS_PYTHON_OR_PIP = re.compile(r"\b(?:python3?(?:\.\d+)?|pip3?(?:\.\d+)?)\b")

# Shell wrapper: [/path/]bash|sh -c <quote><inner><quote>
_SHELL_WRAPPER_RE = re.compile(
    r"^(?P<shell>(?:/\S+/)?(?:ba)?sh\s+-c\s+)(?P<quote>['\"])(?P<inner>.+)(?P=quote)$",
    re.DOTALL,
)

# Prefix stripping patterns
_SUDO_RE = re.compile(r"^(sudo\s+(?:-\w+\s+)*)")
_ENV_RE = re.compile(r"^(env\s+(?:\S+=\S+\s+)*)")
_PATH_RE = re.compile(r"^/\S+/")

# Executable patterns (with optional version)
_PYTHON_EXE_RE = re.compile(r"^python3?(?:\.\d+)?\s+")
_PIP_INSTALL_RE = re.compile(r"^pip3?(?:\.\d+)?\s+install\s+")
_PIP_RE = re.compile(r"^pip3?(?:\.\d+)?\s+")


def is_uv_available() -> bool:
    """Check if uv is available in PATH."""
    return shutil.which("uv") is not None


def is_uv_project(root: Path | None = None) -> bool:
    """Check if the directory has a pyproject.toml (UV-managed project)."""
    root = root or Path.cwd()
    return (root / "pyproject.toml").exists()


def is_uv_command(command: str) -> bool:
    """Return True if the command already uses uv."""
    return command.strip().startswith("uv")


def transform_command(command: str) -> str:
    """Transform a compound command, converting python/pip parts to uv equivalents.

    NOTE: Naive ``&&`` splitting — if ``&&`` appears *inside* a quoted
    ``bash -c "..."`` argument the split will be incorrect.  This is
    acceptable because the transform is best-effort (the command is
    already blocked; the suggestion is a convenience).
    """
    if "&&" in command:
        parts = command.split("&&")
        transformed = []
        for part in parts:
            stripped = part.strip()
            if _HAS_PYTHON_OR_PIP.search(stripped):
                transformed.append(_transform_single(stripped))
            else:
                transformed.append(stripped)
        return " && ".join(transformed)
    return _transform_single(command)


def _strip_prefix(command: str) -> tuple[str, str]:
    """Strip sudo/env modifier prefixes, returning (kept_prefix, core_command).

    The absolute-path component (e.g. ``/usr/bin/``) is stripped but
    **not** returned — the uv replacement doesn't need it.
    """
    prefix = ""
    rest = command

    m = _SUDO_RE.match(rest)
    if m:
        prefix += m.group(1)
        rest = rest[m.end() :]

    m = _ENV_RE.match(rest)
    if m:
        prefix += m.group(1)
        rest = rest[m.end() :]

    # Drop absolute path — uv replaces the executable entirely
    rest = _PATH_RE.sub("", rest)

    return prefix, rest


def _transform_single(command: str) -> str:
    """Transform a single python/pip command to its uv equivalent."""
    # Handle shell wrappers by transforming the inner command
    m = _SHELL_WRAPPER_RE.match(command)
    if m:
        transformed_inner = transform_command(m.group("inner"))
        q = m.group("quote")
        return f"{m.group('shell')}{q}{transformed_inner}{q}"

    prefix, core = _strip_prefix(command)

    if _PYTHON_EXE_RE.match(core):
        return prefix + _PYTHON_EXE_RE.sub("uv run python ", core)
    if _PIP_INSTALL_RE.match(core):
        return prefix + _PIP_INSTALL_RE.sub("uv add ", core)
    if _PIP_RE.match(core):
        return prefix + _PIP_RE.sub("uv pip ", core)

    return command
