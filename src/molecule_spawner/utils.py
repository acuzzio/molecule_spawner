import bpy
from mathutils import Vector


def srgb_to_linear(srgb):
    if srgb <= 0.04045:
        return srgb / 12.92
    return ((srgb + 0.055) / 1.055) ** 2.4


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    srgb = tuple(int(hex_color[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(srgb_to_linear(c) for c in srgb)


def parse_smiles_to_atoms(smiles, random_seed=42):
    try:
        from rdkit import Chem
        from rdkit.Chem import AllChem
    except ImportError:
        return None, "RDKit not installed"

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None, f"Invalid SMILES: {smiles}"

    mol = Chem.AddHs(mol)
    AllChem.EmbedMolecule(mol, randomSeed=random_seed)
    AllChem.MMFFOptimizeMolecule(mol)

    conf = mol.GetConformer()
    atoms_data = [(atom.GetSymbol(), tuple(conf.GetAtomPosition(atom.GetIdx()))) for atom in mol.GetAtoms()]
    formula = Chem.rdMolDescriptors.CalcMolFormula(mol)
    return atoms_data, formula


def animate_trajectory(atom_objects, trajectory_positions, start_frame=1):
    for frame_idx, frame_positions in enumerate(trajectory_positions):
        blender_frame = start_frame + frame_idx
        for atom_idx, atom_obj in enumerate(atom_objects):
            atom_obj.location = frame_positions[atom_idx]
            atom_obj.keyframe_insert(data_path="location", frame=blender_frame)


def parse_xyz_file(filepath):
    frames = []
    with open(filepath, "r") as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        num_atoms = int(lines[i].strip())
        i += 2
        atoms_data = []
        for _ in range(num_atoms):
            parts = lines[i].strip().split()
            atoms_data.append((parts[0], (float(parts[1]), float(parts[2]), float(parts[3]))))
            i += 1
        frames.append(atoms_data)

    return frames, num_atoms


ATOMIC_COLORS_HEX = {
    "H": "#E6E6E6", "C": "#5170FF", "N": "#3050F8", "O": "#FF0D0D",
    "F": "#90E050", "P": "#FF8000", "S": "#FFFF30", "Cl": "#1FF01F",
    "Br": "#A62929", "I": "#940094", "He": "#D9FFFF", "Ne": "#B3E3F5",
    "Ar": "#80D1E3", "Li": "#CC80FF", "Be": "#C2FF00", "B": "#FFB5B5", "Na": "#AB5CF2",
}

ATOMIC_COLORS = {elem: hex_to_rgb(hex_color) for elem, hex_color in ATOMIC_COLORS_HEX.items()}

VAN_DER_WAALS_RADII = {
    "H": 1.20, "C": 1.70, "N": 1.55, "O": 1.52, "F": 1.47, "P": 1.80,
    "S": 1.80, "Cl": 1.75, "Br": 1.85, "I": 1.98, "He": 1.40, "Ne": 1.54,
    "Ar": 1.88, "Li": 1.82, "Be": 1.53, "B": 1.92, "Na": 2.27,
}

COVALENT_RADII = {
    "H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57, "P": 1.07,
    "S": 1.05, "Cl": 1.02, "Br": 1.20, "I": 1.39, "He": 0.28, "Ne": 0.58,
    "Ar": 1.06, "Li": 1.28, "Be": 0.96, "B": 0.84, "Na": 1.66,
}


def get_or_create_material(element):
    mat_name = f"Element.{element}"
    if mat_name in bpy.data.materials:
        return bpy.data.materials[mat_name]

    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()

    color = ATOMIC_COLORS.get(element, (0.8, 0.8, 0.8))

    output_node = nodes.new(type="ShaderNodeOutputMaterial")
    output_node.location = (400, 0)

    mix_shader = nodes.new(type="ShaderNodeMixShader")
    mix_shader.location = (200, 0)

    layer_weight = nodes.new(type="ShaderNodeLayerWeight")
    layer_weight.location = (0, 100)
    layer_weight.inputs["Blend"].default_value = 0.4

    bsdf = nodes.new(type="ShaderNodeBsdfPrincipled")
    bsdf.location = (0, -100)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.3
    bsdf.inputs["Specular IOR Level"].default_value = 0.5

    diffuse_black = nodes.new(type="ShaderNodeBsdfDiffuse")
    diffuse_black.location = (0, -300)
    diffuse_black.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)

    links = mat.node_tree.links
    links.new(layer_weight.outputs["Facing"], mix_shader.inputs["Fac"])
    links.new(bsdf.outputs["BSDF"], mix_shader.inputs[1])
    links.new(diffuse_black.outputs["BSDF"], mix_shader.inputs[2])
    links.new(mix_shader.outputs["Shader"], output_node.inputs["Surface"])

    return mat


def create_atom(element, position, name, scale_factor=0.3, collection=None):
    radius = VAN_DER_WAALS_RADII.get(element, 1.5) * scale_factor
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=position, segments=32, ring_count=16)
    atom_obj = bpy.context.active_object
    atom_obj.name = name

    mat = get_or_create_material(element)
    if atom_obj.data.materials:
        atom_obj.data.materials[0] = mat
    else:
        atom_obj.data.materials.append(mat)

    if collection:
        for col in atom_obj.users_collection:
            col.objects.unlink(atom_obj)
        collection.objects.link(atom_obj)

    bpy.ops.object.select_all(action="DESELECT")
    atom_obj.select_set(True)
    bpy.ops.object.shade_smooth()

    subsurf = atom_obj.modifiers.new(name="Subdivision", type="SUBSURF")
    subsurf.levels = 3
    subsurf.render_levels = 3

    return atom_obj


def create_bond(atom1_obj, atom2_obj, name, radius=0.1, collection=None):
    pos1 = Vector(atom1_obj.location)
    pos2 = Vector(atom2_obj.location)

    curve_data = bpy.data.curves.new(name=f"{name}_data", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 4
    curve_data.resolution_u = 12

    spline = curve_data.splines.new(type="POLY")
    spline.points.add(1)
    spline.points[0].co = (pos1.x, pos1.y, pos1.z, 1.0)
    spline.points[1].co = (pos2.x, pos2.y, pos2.z, 1.0)

    bond_obj = bpy.data.objects.new(name, curve_data)
    bond_obj.location = (0, 0, 0)

    if collection:
        collection.objects.link(bond_obj)
    else:
        bpy.context.scene.collection.objects.link(bond_obj)

    if "Bond.Material" not in bpy.data.materials:
        bond_mat = bpy.data.materials.new(name="Bond.Material")
        bond_mat.use_nodes = True
        nodes = bond_mat.node_tree.nodes
        nodes.clear()
        output_node = nodes.new(type="ShaderNodeOutputMaterial")
        output_node.location = (200, 0)
        diffuse_black = nodes.new(type="ShaderNodeBsdfDiffuse")
        diffuse_black.location = (0, 0)
        diffuse_black.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        bond_mat.node_tree.links.new(diffuse_black.outputs["BSDF"], output_node.inputs["Surface"])
    else:
        bond_mat = bpy.data.materials["Bond.Material"]

    if bond_obj.data.materials:
        bond_obj.data.materials[0] = bond_mat
    else:
        bond_obj.data.materials.append(bond_mat)

    hook1 = bond_obj.modifiers.new(name=f"Hook_{atom1_obj.name}", type="HOOK")
    hook1.object = atom1_obj
    hook1.vertex_indices_set([0])
    hook1.center = pos1

    hook2 = bond_obj.modifiers.new(name=f"Hook_{atom2_obj.name}", type="HOOK")
    hook2.object = atom2_obj
    hook2.vertex_indices_set([1])
    hook2.center = pos2

    return bond_obj


def detect_bonds(atoms_data, tolerance=1.2):
    bonds = []
    for i in range(len(atoms_data)):
        for j in range(i + 1, len(atoms_data)):
            elem1, pos1 = atoms_data[i]
            elem2, pos2 = atoms_data[j]
            distance = (Vector(pos1) - Vector(pos2)).length
            r1 = COVALENT_RADII.get(elem1, 0.7)
            r2 = COVALENT_RADII.get(elem2, 0.7)
            if distance <= (r1 + r2) * tolerance:
                bonds.append((i, j))
    return bonds


def create_molecule(name, atoms_data, bonds=None, auto_detect_bonds=True, scale_factor=0.3):
    collection_name = f"Molecule.{name}"
    counter = 1
    unique_name = collection_name
    while unique_name in bpy.data.collections:
        unique_name = f"{collection_name}.{counter:03d}"
        counter += 1

    collection = bpy.data.collections.new(unique_name)
    bpy.context.scene.collection.children.link(collection)

    bpy.ops.object.empty_add(location=(0, 0, 0))
    parent_empty = bpy.context.active_object
    parent_empty.name = unique_name
    parent_empty.empty_display_type = "SPHERE"
    parent_empty.empty_display_size = 0.5

    for col in parent_empty.users_collection:
        col.objects.unlink(parent_empty)
    collection.objects.link(parent_empty)

    atom_objects = []
    for i, (element, position) in enumerate(atoms_data):
        atom_name = f"{unique_name}.Atom.{element}{i}"
        atom_obj = create_atom(element, position, atom_name, scale_factor=scale_factor, collection=collection)
        atom_obj.parent = parent_empty
        atom_objects.append(atom_obj)

    if bonds is None and auto_detect_bonds:
        bonds = detect_bonds(atoms_data)

    bond_objects = []
    if bonds:
        for i, (idx1, idx2) in enumerate(bonds):
            bond_name = f"{unique_name}.Bond.{i}"
            bond_obj = create_bond(atom_objects[idx1], atom_objects[idx2], bond_name, collection=collection)
            bond_obj.parent = parent_empty
            bond_objects.append(bond_obj)

    bpy.ops.object.select_all(action="DESELECT")
    parent_empty.select_set(True)
    bpy.context.view_layer.objects.active = parent_empty

    return parent_empty, atom_objects, bond_objects, collection
