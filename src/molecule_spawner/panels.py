import bpy


class MOLECULE_SPAWNER_PT_main_panel(bpy.types.Panel):
    bl_label = "Alessio Molecular Tools"
    bl_idname = "MOLECULE_SPAWNER_PT_main_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Molecules"

    def draw(self, context):
        layout = self.layout
        box = layout.box()
        box.label(text="v0.0.19", icon="INFO")
        layout.separator()

        box = layout.box()
        box.label(text="From SMILES", icon="EXPERIMENTAL")
        row = box.row()
        row.scale_y = 1.5
        row.operator("molecule_spawner.load_smiles", text="Single Molecule")
        row = box.row()
        row.scale_y = 1.5
        row.operator("molecule_spawner.load_multiple_smiles", text="N Molecules", icon="DUPLICATE")

        box = layout.box()
        box.label(text="From XYZ File", icon="IMPORT")
        row = box.row()
        row.scale_y = 1.5
        row.operator("molecule_spawner.load_xyz", text="Load XYZ", icon="FILE")

        box = layout.box()
        box.label(text="Thermal Trajectory", icon="ANIM")
        row = box.row()
        row.scale_y = 1.5
        row.operator("molecule_spawner.md_trajectory", text="From SMILES")

        layout.separator()
        box = layout.box()
        box.label(text="Surfactants", icon="MOD_FLUIDSIM")
        row = box.row()
        row.scale_y = 1.5
        row.operator("molecule_spawner.spawn_surfactants", text="Spawn All Surfactants")

        layout.separator()
        box = layout.box()
        box.label(text="Metaballs", icon="META_BALL")
        row = box.row()
        row.scale_y = 1.5
        row.operator("molecule_spawner.create_metaballs_all", text="Create for All Atoms")
