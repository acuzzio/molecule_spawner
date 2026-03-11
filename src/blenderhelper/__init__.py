import importlib

import bpy

bl_info = {
    "name": "Molecular Visualization",
    "author": "Alessio",
    "version": (0, 0, 19),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Molecules Tab",
    "description": "Load and visualize molecular structures",
    "category": "Import-Export",
}

from . import operators, panels, utils

if "bpy" in locals():
    importlib.reload(operators)
    importlib.reload(panels)
    importlib.reload(utils)

classes = (
    operators.BLENDERHELPER_OT_load_smiles,
    operators.BLENDERHELPER_OT_load_multiple_smiles,
    operators.BLENDERHELPER_OT_md_trajectory,
    operators.BLENDERHELPER_OT_create_metaballs_all,
    operators.BLENDERHELPER_OT_spawn_surfactants,
    operators.BLENDERHELPER_OT_load_xyz,
    panels.BLENDERHELPER_PT_main_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    print(
        f"Molecular Visualization v{bl_info['version'][0]}.{bl_info['version'][1]}.{bl_info['version'][2]} loaded!"
    )


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
