"""Shared logic for detecting and transforming Python-related commands."""

import re

# ---------------------------------------------------------------------------
# Building blocks for composable pattern matching
# ---------------------------------------------------------------------------

# Executable names with optional version suffix (python3.11, pip3.12)
_PYTHON_EXE = r"python3?(?:\.\d+)?"
_PIP_EXE = r"pip3?(?:\.\d+)?"

# Optional absolute-path prefix (/usr/bin/, /home/user/.local/bin/, etc.)
_OPT_PATH = r"(?:/\S+/)?"

# Optional command modifiers that can precede the real command.
# Handles:  sudo [-H] [-E] ...  and  env [VAR=val ...]
# The outer * allows chaining (e.g. "env VAR=x sudo python3").
_OPT_PREFIX = (
    r"(?:"
    r"sudo\s+(?:-\w+\s+)*"
    r"|"
    r"env\s+(?:\S+=\S+\s+)*"
    r")*"
)

# Full executable: [prefix(es)] [/path/] executable
_FULL_PYTHON = _OPT_PREFIX + _OPT_PATH + _PYTHON_EXE
_FULL_PIP = _OPT_PREFIX + _OPT_PATH + _PIP_EXE

# ---------------------------------------------------------------------------
# Compiled detection patterns
# ---------------------------------------------------------------------------

PYTHON_EXEC_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p)
    for p in (
        # ── python at start ──────────────────────────────────────────────
        rf"^{_FULL_PYTHON}\s+",
        rf"^{_FULL_PYTHON}\s*$",
        # ── python after pipe (with or without trailing args) ────────────
        rf"\|\s*{_FULL_PYTHON}\s+",
        rf"\|\s*{_FULL_PYTHON}\s*$",
        # ── python after ; or && ─────────────────────────────────────────
        rf";\s*{_FULL_PYTHON}\s+",
        rf"&&\s*{_FULL_PYTHON}\s+",
        # ── pip at start ─────────────────────────────────────────────────
        rf"^{_FULL_PIP}\s+",
        # ── pip after pipe, ;, or && ─────────────────────────────────────
        rf"\|\s*{_FULL_PIP}\s+",
        rf";\s*{_FULL_PIP}\s+",
        rf"&&\s*{_FULL_PIP}\s+",
        # ── shell wrapper: [/path/]bash|sh -c '...<python|pip>...' ───────
        # (?s) enables DOTALL so .* spans newlines in heredoc bodies.
        rf"(?s)(?:/\S+/)?(?:ba)?sh\s+-c\s+['\"].*\b(?:{_PYTHON_EXE}|{_PIP_EXE})\b",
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
