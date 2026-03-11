.PHONY: install test jupyterlab clean docs help

help:
	@echo "Available commands:"
	@echo "  make install     - Install dependencies"
	@echo "  make test        - Run tests"
	@echo "  make jupyterlab  - Launch JupyterLab"
	@echo "  make docs        - Serve documentation with live reload"
	@echo "  make clean       - Remove cache files"

install:
	uv sync --extra dev --extra docs

test:
	uv run pytest

jupyterlab:
	uv run jupyter lab

docs:
	uv run mkdocs serve

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf site/ htmlcov/ .coverage
