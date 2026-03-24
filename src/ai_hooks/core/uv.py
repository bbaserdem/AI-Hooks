"""UV-specific detection and command transformation."""

import re
import shutil
from pathlib import Path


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
    """Transform a compound command, converting python/pip parts to uv equivalents."""
    if "&&" in command:
        parts = command.split("&&")
        transformed = []
        for part in parts:
            stripped = part.strip()
            if re.search(r"\b(python3?|pip3?)\b", stripped):
                transformed.append(_transform_single(stripped))
            else:
                transformed.append(stripped)
        return " && ".join(transformed)
    return _transform_single(command)


def _transform_single(command: str) -> str:
    """Transform a single python/pip command to its uv equivalent."""
    if re.match(r"^python3?\s+", command):
        return re.sub(r"^python3?\s+", "uv run python ", command)
    if re.match(r"^pip3?\s+install\s+", command):
        return re.sub(r"^pip3?\s+install\s+", "uv add ", command)
    if re.match(r"^pip3?\s+", command):
        return re.sub(r"^pip3?\s+", "uv pip ", command)
    return command
