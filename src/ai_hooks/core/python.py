"""Shared logic for detecting and transforming Python-related commands."""

import re

# Regex patterns that match python/pip execution in a command string
PYTHON_EXEC_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p)
    for p in (
        r"^python3?\s+",
        r"^python3?\s*$",
        r"\|\s*python3?\s+",
        r";\s*python3?\s+",
        r"&&\s*python3?\s+",
        r"^pip3?\s+",
        r"\|\s*pip3?\s+",
        r";\s*pip3?\s+",
        r"&&\s*pip3?\s+",
    )
)

# Prefixes for commands that are never Python-related
SKIP_PREFIXES: tuple[str, ...] = (
    "git ",
    "cd ",
    "ls ",
    "cat ",
    "echo ",
    "grep ",
    "find ",
    "mkdir ",
    "rm ",
    "cp ",
    "mv ",
    "curl ",
    "wget ",
    "which ",
    "touch ",
    "chmod ",
    "chown ",
    "ln ",
    "tar ",
    "zip ",
    "unzip ",
    "head ",
    "tail ",
    "less ",
    "more ",
    "wc ",
    "sort ",
    "diff ",
    "sed ",
    "awk ",
    "cut ",
    "tr ",
    "xargs ",
    "tee ",
    "date ",
    "pwd ",
    "whoami ",
    "env ",
    "export ",
    "source ",
    ".",
    "npm ",
    "npx ",
    "node ",
    "yarn ",
    "pnpm ",
    "cargo ",
    "rustc ",
    "go ",
    "make ",
    "cmake ",
    "docker ",
    "kubectl ",
    "brew ",
    "apt ",
    "apt-get ",
    "yum ",
    "dnf ",
    "pacman ",
)

# Keywords that suggest Python/package activity in notification messages
PYTHON_KEYWORDS: tuple[str, ...] = (
    "python",
    "pip",
    "install",
    "package",
    "dependency",
)


def is_python_command(command: str) -> bool:
    """Return True if the command invokes python or pip."""
    return any(p.search(command) for p in PYTHON_EXEC_PATTERNS)


def is_skippable_command(command: str) -> bool:
    """Return True if the command is clearly not Python-related."""
    stripped = command.strip()
    return any(stripped.startswith(prefix) for prefix in SKIP_PREFIXES)


def has_python_keywords(text: str) -> bool:
    """Return True if the text contains Python-related keywords."""
    lower = text.lower()
    return any(kw in lower for kw in PYTHON_KEYWORDS)
