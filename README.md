# molecule_spawner

Blender add-on for loading, spawning, and visualizing molecular structures.

## What it does

The add-on adds a **Molecules** panel in Blender with operators to:
- Load a molecule from SMILES
- Spawn multiple molecule instances
- Load XYZ files (single frame or trajectory)
- Generate thermal trajectory animation
- Spawn surfactant variants
- Build scene-wide metaballs from atoms

## Requirements

- Python 3.13+
- [uv](https://github.com/astral-sh/uv)
- Blender 4.x (for running the add-on)

## Setup

```bash
git clone git@github.com:acuzzio/molecule_spawner.git
cd molecule_spawner
make install
```

`make install` runs `uv sync --extra dev` and creates `.venv`.

## Common Commands

```bash
make install      # Install/update dependencies
make clean        # Remove caches/build artifacts
```

Equivalent direct commands:

```bash
uv sync
```

## Blender Add-on Link (WSL)

Use the helper script to symlink the local package into Blender's add-ons folder:

```bash
./wsl_blender_link_helper.sh
```

Then in Blender:
1. Open `Edit -> Preferences -> Add-ons`
2. Search for `molecule_spawner`
3. Enable the add-on

## Project Layout

```text
src/molecule_spawner/   # Add-on source package
wsl_blender_link_helper.sh   # WSL helper to symlink add-on into Blender
```

## Notes

- The package is installed in editable mode; changes under `src/molecule_spawner/` are picked up immediately.
