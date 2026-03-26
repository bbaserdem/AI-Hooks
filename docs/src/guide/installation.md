# Installation

## From source (development)

Clone the repository and install with [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/bbaserdem/AI-Hooks.git
cd AI-Hooks
uv sync
```

This installs the `ai-hooks` CLI into the project's virtual environment. Run it with:

```bash
uv run ai-hooks --help
```

## As a tool (global install)

To make `ai-hooks` available system-wide:

```bash
uv tool install .
```

Or from the repository directly:

```bash
uv tool install git+https://github.com/bbaserdem/AI-Hooks.git
```

## Requirements

- Python >= 3.13
- [uv](https://docs.astral.sh/uv/) (for the uv hook to have something to enforce)
