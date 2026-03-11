import importlib

import bpy

__version__ = "0.1.0"

bl_info = {
    "name": "Molecular Visualization",
    "author": "Alessio",
    "version": (0, 0, 19),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Molecules Tab",
    "description": "Load and visualize molecular structures",
    "category": "Import-Export",
}

operators = None
panels = None
utils = None
classes = ()


def _load_modules():
    global operators, panels, utils, classes

    from . import operators as operators_module
    from . import panels as panels_module
    from . import utils as utils_module

    operators = operators_module
    panels = panels_module
    utils = utils_module

    if "bpy" in locals():
        importlib.reload(operators)
        importlib.reload(panels)
        importlib.reload(utils)

    classes = (
        operators.MOLECULE_SPAWNER_OT_load_smiles,
        operators.MOLECULE_SPAWNER_OT_load_multiple_smiles,
        operators.MOLECULE_SPAWNER_OT_md_trajectory,
        operators.MOLECULE_SPAWNER_OT_create_metaballs_all,
        operators.MOLECULE_SPAWNER_OT_spawn_surfactants,
        operators.MOLECULE_SPAWNER_OT_load_xyz,
        panels.MOLECULE_SPAWNER_PT_main_panel,
    )


def register():
    if not classes:
        _load_modules()
    for cls in classes:
        bpy.utils.register_class(cls)
    print(
        f"Molecular Visualization v{bl_info['version'][0]}.{bl_info['version'][1]}.{bl_info['version'][2]} loaded!"
    )


def unregister():
    if not classes:
        return
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
