# AI Hooks

**ai-hooks** is a Python package that provides executable hooks for AI coding tools. It intercepts tool invocations made by AI agents and enforces project conventions — like using `uv` instead of raw `pip`/`python` commands.

## Why?

AI coding agents (Claude Code, OpenCode, etc.) frequently run shell commands on your behalf. Without guardrails, they'll happily `pip install` into your global environment or invoke `python` directly when your project expects `uv`.

ai-hooks sits between the agent and the shell, catching these mistakes before they happen and suggesting the correct alternative.

## Features

- **Multi-agent support** — works with Claude Code and OpenCode out of the box, extensible to any agent via adapters
- **Hook library** — currently ships the `uv` hook for Python package management; designed for easy addition of new hooks
- **Robust detection** — catches `pip`, `python`, `bash -c "pip ..."`, `sudo pip`, absolute paths, versioned executables, piped commands, and more
- **Actionable suggestions** — doesn't just block; tells the agent exactly what command to run instead

## Disclaimer

Coded with AI, overseen by human.
