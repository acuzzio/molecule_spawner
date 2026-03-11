import math
import bpy
from . import utils


class MOLECULE_SPAWNER_OT_load_smiles(bpy.types.Operator):
    bl_idname = "molecule_spawner.load_smiles"
    bl_label = "Load from SMILES"
    bl_description = "Convert SMILES string to 3D molecule structure"
    bl_options = {"REGISTER", "UNDO"}

    smiles: bpy.props.StringProperty(name="SMILES", default="CCO")
    show_bonds: bpy.props.BoolProperty(name="Show Bonds", default=False)
    sphere_scale: bpy.props.FloatProperty(name="Sphere Scale", default=0.5, min=0.1, max=2.0)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "smiles")
        layout.prop(self, "show_bonds")
        layout.prop(self, "sphere_scale")

    def execute(self, context):
        import time
        atoms_data, result = utils.parse_smiles_to_atoms(self.smiles, random_seed=int(time.time() * 1000) % 2**31)
        if atoms_data is None:
            self.report({"ERROR"}, result)
            return {"CANCELLED"}
        utils.create_molecule(f"SMILES_{self.smiles[:10]}", atoms_data,
                             auto_detect_bonds=self.show_bonds, scale_factor=self.sphere_scale)
        self.report({"INFO"}, f"Loaded {result}")
        return {"FINISHED"}


class MOLECULE_SPAWNER_OT_load_multiple_smiles(bpy.types.Operator):
    bl_idname = "molecule_spawner.load_multiple_smiles"
    bl_label = "Load N Molecules"
    bl_description = "Create multiple copies with random displacements"
    bl_options = {"REGISTER", "UNDO"}

    smiles: bpy.props.StringProperty(name="SMILES", default="CCO")
    num_molecules: bpy.props.IntProperty(name="Number", default=5, min=1, max=100)
    displacement: bpy.props.FloatProperty(name="Displacement (Å)", default=10.0, min=0.0, max=100.0)
    show_bonds: bpy.props.BoolProperty(name="Show Bonds", default=False)
    sphere_scale: bpy.props.FloatProperty(name="Sphere Scale", default=0.5, min=0.1, max=2.0)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=400)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "smiles")
        layout.prop(self, "num_molecules")
        layout.prop(self, "displacement")
        layout.separator()
        layout.prop(self, "show_bonds")
        layout.prop(self, "sphere_scale")

    def execute(self, context):
        import random
        import time
        base_seed = int(time.time() * 1000)

        for i in range(self.num_molecules):
            atoms_data, result = utils.parse_smiles_to_atoms(self.smiles, random_seed=(base_seed + i) % 2**31)
            if atoms_data is None:
                self.report({"ERROR"}, result)
                return {"CANCELLED"}
            parent, atoms, bonds, collection = utils.create_molecule(
                f"Multi_{self.smiles[:10]}_{i}", atoms_data,
                auto_detect_bonds=self.show_bonds, scale_factor=self.sphere_scale)
            empty = bpy.data.objects.new(f"Controller_{self.smiles[:10]}_{i}", None)
            empty.empty_display_type = "SPHERE"
            empty.empty_display_size = 1.0
            collection.objects.link(empty)
            empty.location = (random.uniform(-self.displacement, self.displacement),
                            random.uniform(-self.displacement, self.displacement),
                            random.uniform(-self.displacement, self.displacement))
            for atom_obj in atoms:
                atom_obj.parent = empty
            for bond_obj in bonds:
                bond_obj.parent = empty

        self.report({"INFO"}, f"Created {self.num_molecules} molecules with controllers")
        return {"FINISHED"}


class MOLECULE_SPAWNER_OT_md_trajectory(bpy.types.Operator):
    bl_idname = "molecule_spawner.md_trajectory"
    bl_label = "Thermal Trajectory"
    bl_description = "Create animated thermal vibration trajectory"
    bl_options = {"REGISTER", "UNDO"}

    smiles: bpy.props.StringProperty(name="SMILES", default="CCO")
    num_frames: bpy.props.IntProperty(name="Frames", default=100, min=10, max=1000)
    temperature: bpy.props.FloatProperty(name="Temperature (K)", default=300.0, min=0.0, max=1000.0)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=400)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "smiles")
        layout.prop(self, "num_frames")
        layout.prop(self, "temperature")

    def execute(self, context):
        import numpy as np
        atoms_data, formula = utils.parse_smiles_to_atoms(self.smiles)
        if atoms_data is None:
            self.report({"ERROR"}, formula)
            return {"CANCELLED"}
        positions = [list(pos) for elem, pos in atoms_data]
        amplitude = 0.05 * math.sqrt(self.temperature / 300.0)
        np.random.seed(42)
        phases = np.random.uniform(0, 2 * math.pi, (len(positions), 3))
        freqs = np.random.uniform(0.5, 2.0, (len(positions), 3))
        trajectory = []
        for frame in range(self.num_frames):
            t = frame / self.num_frames
            frame_pos = []
            for i, (x, y, z) in enumerate(positions):
                vx = amplitude * math.sin(2 * math.pi * freqs[i, 0] * t + phases[i, 0])
                vy = amplitude * math.sin(2 * math.pi * freqs[i, 1] * t + phases[i, 1])
                vz = amplitude * math.sin(2 * math.pi * freqs[i, 2] * t + phases[i, 2])
                frame_pos.append((x + vx, y + vy, z + vz))
            trajectory.append(frame_pos)
        _, atoms, _, _ = utils.create_molecule(f"Traj_{self.smiles[:10]}", atoms_data, auto_detect_bonds=True)
        context.scene.frame_start = 1
        context.scene.frame_end = self.num_frames
        utils.animate_trajectory(atoms, trajectory, start_frame=1)
        context.scene.frame_current = 1
        self.report({"INFO"}, f"Trajectory: {formula}, {self.num_frames} frames")
        return {"FINISHED"}


class MOLECULE_SPAWNER_OT_create_metaballs_all(bpy.types.Operator):
    bl_idname = "molecule_spawner.create_metaballs_all"
    bl_label = "Create Metaballs for All Atoms"
    bl_description = "Create one shared metaball for all atoms in the scene"
    bl_options = {"REGISTER", "UNDO"}

    metaball_scale: bpy.props.FloatProperty(name="Metaball Scale", default=3.5, min=0.1, max=10.0)
    threshold: bpy.props.FloatProperty(name="Threshold", default=0.01, min=0.001, max=1.0)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "metaball_scale")
        layout.prop(self, "threshold")

    def execute(self, context):
        all_atoms = [obj for obj in bpy.data.objects if len(obj.name.split(".")) >= 2 and obj.name.split(".")[-2] == "Atom"]

        if not all_atoms:
            self.report({"WARNING"}, "No atoms found in scene")
            return {"CANCELLED"}

        if "Scene.Metaball" in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects["Scene.Metaball"], do_unlink=True)

        metaball_data = bpy.data.metaballs.new("Scene.Metaball")
        metaball_obj = bpy.data.objects.new("Scene.Metaball", metaball_data)
        bpy.context.scene.collection.objects.link(metaball_obj)
        metaball_data.resolution = 0.1
        metaball_data.render_resolution = 0.05
        metaball_data.threshold = self.threshold

        for atom_obj in all_atoms:
            radius = atom_obj.dimensions.x * self.metaball_scale
            meta_element = metaball_data.elements.new()
            meta_element.co = atom_obj.location
            meta_element.radius = radius

            for axis_idx, axis in enumerate(['x', 'y', 'z']):
                driver = meta_element.driver_add("co", axis_idx).driver
                driver.type = 'AVERAGE'
                var = driver.variables.new()
                var.name = axis
                var.type = 'TRANSFORMS'
                var.targets[0].id = atom_obj
                var.targets[0].transform_type = f'LOC_{axis.upper()}'
                var.targets[0].transform_space = 'WORLD_SPACE'

        if "Metaball.Material" not in bpy.data.materials:
            meta_mat = bpy.data.materials.new(name="Metaball.Material")
            meta_mat.use_nodes = True
            nodes = meta_mat.node_tree.nodes
            nodes.clear()
            output_node = nodes.new(type="ShaderNodeOutputMaterial")
            output_node.location = (400, 0)
            mix_shader = nodes.new(type="ShaderNodeMixShader")
            mix_shader.location = (200, 0)
            layer_weight = nodes.new(type="ShaderNodeLayerWeight")
            layer_weight.location = (0, 100)
            layer_weight.inputs["Blend"].default_value = 0.4
            transparent = nodes.new(type="ShaderNodeBsdfTransparent")
            transparent.location = (0, -50)
            transparent.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
            principled = nodes.new(type="ShaderNodeBsdfPrincipled")
            principled.location = (0, -200)
            color = utils.hex_to_rgb("#5170FF")
            principled.inputs["Base Color"].default_value = (*color, 1.0)
            meta_mat.node_tree.links.new(layer_weight.outputs["Facing"], mix_shader.inputs["Fac"])
            meta_mat.node_tree.links.new(transparent.outputs["BSDF"], mix_shader.inputs[1])
            meta_mat.node_tree.links.new(principled.outputs["BSDF"], mix_shader.inputs[2])
            meta_mat.node_tree.links.new(mix_shader.outputs["Shader"], output_node.inputs["Surface"])
        else:
            meta_mat = bpy.data.materials["Metaball.Material"]

        if metaball_obj.data.materials:
            metaball_obj.data.materials[0] = meta_mat
        else:
            metaball_obj.data.materials.append(meta_mat)

        self.report({"INFO"}, f"Created metaballs for {len(all_atoms)} atoms")
        return {"FINISHED"}


class MOLECULE_SPAWNER_OT_spawn_surfactants(bpy.types.Operator):
    bl_idname = "molecule_spawner.spawn_surfactants"
    bl_label = "Spawn All Surfactants"
    bl_description = "Spawn one instance of each surfactant for selected tail"
    bl_options = {"REGISTER", "UNDO"}

    tail_choice: bpy.props.EnumProperty(
        name="Tail",
        description="Select tail chain",
        items=[
            ("C12", "C12", "12 carbon chain"),
            ("C14", "C14", "14 carbon chain"),
        ]
    )
    show_bonds: bpy.props.BoolProperty(name="Show Bonds", default=True)
    sphere_scale: bpy.props.FloatProperty(name="Sphere Scale", default=0.5, min=0.1, max=2.0)
    spacing: bpy.props.FloatProperty(name="Spacing (Å)", default=15.0, min=5.0, max=50.0)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=400)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "tail_choice")
        layout.prop(self, "spacing")
        layout.separator()
        layout.prop(self, "show_bonds")
        layout.prop(self, "sphere_scale")

    def execute(self, context):
        from . import surfactants
        import time

        tail_smiles = surfactants.tails[self.tail_choice]
        base_seed = int(time.time() * 1000)

        all_surfactants = []
        for category, heads in surfactants.head_groups.items():
            for head_name, head_smiles in heads:
                surfactant_smiles = head_smiles.replace("*", tail_smiles)
                surfactant_name = f"{head_name}_{self.tail_choice}"
                all_surfactants.append((surfactant_name, surfactant_smiles, category))

        total = len(all_surfactants)
        context.window_manager.progress_begin(0, total)

        x_offset = 0.0
        for idx, (surf_name, surf_smiles, category) in enumerate(all_surfactants):
            context.window_manager.progress_update(idx)
            atoms_data, result = utils.parse_smiles_to_atoms(surf_smiles, random_seed=(base_seed + idx) % 2**31)
            if atoms_data is None:
                self.report({"WARNING"}, f"Failed to load {surf_name}: {result}")
                continue

            parent, atoms, bonds, collection = utils.create_molecule(
                surf_name, atoms_data,
                auto_detect_bonds=self.show_bonds, scale_factor=self.sphere_scale
            )

            empty = bpy.data.objects.new(f"Surfactant_{surf_name}", None)
            empty.empty_display_type = "SPHERE"
            empty.empty_display_size = 2.0
            collection.objects.link(empty)
            empty.location = (x_offset, 0, 0)

            for atom_obj in atoms:
                atom_obj.parent = empty
            for bond_obj in bonds:
                bond_obj.parent = empty

            text_data = bpy.data.curves.new(name=f"Text_{surf_name}", type='FONT')
            text_data.body = surf_name
            text_data.size = 1.5
            text_obj = bpy.data.objects.new(f"Label_{surf_name}", text_data)
            collection.objects.link(text_obj)
            text_obj.parent = empty
            text_obj.location = (0, 10, 0)

            if "Text.Black" not in bpy.data.materials:
                text_mat = bpy.data.materials.new(name="Text.Black")
                text_mat.use_nodes = True
                nodes = text_mat.node_tree.nodes
                nodes.clear()
                output_node = nodes.new(type="ShaderNodeOutputMaterial")
                output_node.location = (200, 0)
                emission = nodes.new(type="ShaderNodeEmission")
                emission.location = (0, 0)
                emission.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
                emission.inputs["Strength"].default_value = 1.0
                text_mat.node_tree.links.new(emission.outputs["Emission"], output_node.inputs["Surface"])
            else:
                text_mat = bpy.data.materials["Text.Black"]

            if text_data.materials:
                text_data.materials[0] = text_mat
            else:
                text_data.materials.append(text_mat)

            x_offset += self.spacing

        context.window_manager.progress_end()
        self.report({"INFO"}, f"Spawned {len(all_surfactants)} surfactants with tail {self.tail_choice}")
        return {"FINISHED"}


class MOLECULE_SPAWNER_OT_load_xyz(bpy.types.Operator):
    bl_idname = "molecule_spawner.load_xyz"
    bl_label = "Load XYZ File"
    bl_description = "Load single or multiframe XYZ file with trajectory animation"
    bl_options = {"REGISTER", "UNDO"}

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.xyz", options={"HIDDEN"})
    draw_bonds: bpy.props.BoolProperty(name="Draw Bonds", default=True)
    sphere_scale: bpy.props.FloatProperty(name="Ball Size", default=0.5, min=0.1, max=2.0)

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def draw(self, context):
        layout = self.layout
        layout.separator()
        layout.label(text="Display Options:")
        layout.prop(self, "draw_bonds")
        layout.prop(self, "sphere_scale")

    def execute(self, context):
        import os
        try:
            frames, num_atoms = utils.parse_xyz_file(self.filepath)
        except Exception as e:
            self.report({"ERROR"}, f"Failed to parse XYZ: {str(e)}")
            return {"CANCELLED"}
        if not frames:
            self.report({"ERROR"}, "No frames found in XYZ file")
            return {"CANCELLED"}
        name = os.path.basename(self.filepath).replace(".xyz", "")
        _, atoms, _, _ = utils.create_molecule(name, frames[0], auto_detect_bonds=self.draw_bonds, scale_factor=self.sphere_scale)
        if len(frames) > 1:
            context.scene.frame_start = 1
            context.scene.frame_end = len(frames)
            trajectory = [[pos for elem, pos in frame] for frame in frames]
            utils.animate_trajectory(atoms, trajectory, start_frame=1)
            context.scene.frame_current = 1
            self.report({"INFO"}, f"Loaded {name}: {num_atoms} atoms, {len(frames)} frames")
        else:
            self.report({"INFO"}, f"Loaded {name}: {num_atoms} atoms")
        return {"FINISHED"}
