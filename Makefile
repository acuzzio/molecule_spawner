.PHONY: install clean help

help:
	@echo "Available commands:"
	@echo "  make install     - Install dependencies"
	@echo "  make clean       - Remove cache files"

install:
	uv sync

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf site/ htmlcov/ .coverage
