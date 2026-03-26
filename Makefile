.PHONY: docs docs-serve docs-clean test lint fmt check

# --- Documentation ---

docs: ## Build documentation
	mdbook build docs

docs-serve: ## Serve documentation locally with live reload
	mdbook serve docs --open

docs-clean: ## Remove built documentation
	rm -rf docs/book

# --- Development ---

test: ## Run test suite
	uv run pytest tests/

lint: ## Run linter
	uv run ruff check src/ tests/

fmt: ## Format code
	uv run ruff format src/ tests/

check: lint test ## Run linter and tests

# --- Help ---

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

.DEFAULT_GOAL := help
