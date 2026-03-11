# blenderhelper

A help for Blender

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for dependency management and Python 3.13.

### 1. Install uv (if not already installed)

On macOS:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone and setup

```bash
git clone git@github.com:Vislesy/blenderhelper.git
cd blenderhelper

# Install dependencies and the package in editable mode
make install
```

This creates a `.venv` virtual environment and installs everything you need, including:
- The `blenderhelper` package (in editable mode)
- JupyterLab for notebooks
- PyTorch and NumPy
- Testing and linting tools
- Pre-commit hooks for automatic code quality checks

**Important**: You never need to manually activate the virtual environment! All commands use `uv run` which automatically uses the `.venv` environment.

## Usage

### From Command Line

Use the Makefile for common tasks:

```bash
make install      # Install dependencies and pre-commit hooks
make jupyterlab   # Launch JupyterLab
make test         # Run tests
make docs         # Serve documentation with live reload
make clean        # Remove cache files
```

Or run commands directly with `uv run`:

```bash
uv run jupyter lab
uv run python scripts/example_script.py
uv run pytest
uv run ruff format .
```

### From VSCode

**First time setup:**

1. Open this folder in VSCode
2. Install recommended extensions (you'll get a prompt):
   - Ruff (formatter/linter)
   - Python
   - Jupyter
3. Select the Python interpreter:
   - Press `Cmd+Shift+P`
   - Type "Python: Select Interpreter"
   - Choose the one in `.venv/bin/python`

**Tips for Mac users:**
- The `.venv` is automatically created by `uv sync`
- All Python commands should use `uv run` to ensure you're using the right environment
- VSCode is already configured to format with ruff on save (see `.vscode/settings.json`)

## Project Structure

```
blenderhelper/
├── src/blenderhelper/  # Main package (editable install)
├── notebooks/                   # Jupyter notebooks
├── tests/                      # Tests with pytest
├── scripts/                    # Utility scripts
├── docs/                       # MkDocs documentation
└── pyproject.toml             # Project configuration
```

## Development

The package is installed in **editable mode**, so changes you make to files in `src/blenderhelper/` are immediately available without reinstalling.

### Pre-commit Hooks

Pre-commit hooks automatically run code quality checks before each commit:
- Format code with ruff
- Lint code with ruff
- Run tests with pytest

The hooks are installed automatically when you run `make install`. To run checks manually:

### Quick Commands

```bash
make test         # Run tests
make docs         # Serve docs with live reload (http://127.0.0.1:8000)
```
