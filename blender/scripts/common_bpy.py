"""Shared Blender 4.0.2 helper utilities for constructing Mole's World 3D scenes.

All scene builder functions take coordinates in Three.js Y-up space (+X right, +Y up, +Z south)
and convert automatically to Blender Z-up space via t2b(x, y, z) = (x, -z, y), so exporting glTF
with export_yup=True lands back at exact matching Three.js coordinates.
"""
import json
import math
import os
import random
import bpy
import bmesh
from mathutils import Euler, Vector

LAYOUT_PATH = "/home/antigravity/mole_love_church/shared/scene_layout.json"
TEX_DIR = "/home/antigravity/mole_love_church/blender/textures"
SCENES_DIR = "/home/antigravity/mole_love_church/blender/scenes"
EXPORTS_DIR = "/home/antigravity/mole_love_church/exports"
RENDERS_DIR = "/home/antigravity/mole_love_church/renders"


def load_layout():
    with open(LAYOUT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def t2b(x, y, z):
    """Convert Three.js (x, y, z) [Y-up] to Blender (x, y, z) [Z-up]."""
    return (x, -z, y)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (SCENES_DIR, EXPORTS_DIR, RENDERS_DIR):
        os.makedirs(d, exist_ok=True)
    return bpy.context.scene.collection


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col=None):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    if col is None:
        bpy.context.scene.collection.objects.link(obj)
    else:
        col.objects.link(obj)
    return obj


def set_smooth(obj, smooth=True):
    if obj.type != "MESH" or not obj.data:
        return
    mesh = obj.data
    vals = [smooth] * len(mesh.polygons)
    if vals:
        mesh.polygons.foreach_set("use_smooth", vals)
    mesh.update()


def make_mat(
    name,
    color=(0.8, 0.8, 0.8),
    roughness=0.58,
    metallic=0.0,
    specular=0.45,
    emission=None,
    emission_strength=0.0,
    alpha=1.0,
    texture_path=None,
    normal_path=None,
    roughness_path=None,
    normal_strength=0.65,
    uv_scale=(1.0, 1.0),
    repeat=True,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.blend_method = "BLEND"

    if emission is not None and emission_strength > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength

    mapping_out = None
    if uv_scale != (1.0, 1.0) and (texture_path or normal_path or roughness_path):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        mapping_out = mp.outputs["Vector"]

    def _resolve(p):
        if not p:
            return None
        fp = p if os.path.isabs(p) else os.path.join(TEX_DIR, p)
        return fp if os.path.exists(fp) else None

    col_fp = _resolve(texture_path)
    if col_fp:
        tex = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(col_fp, check_existing=True)
        img.pack()
        tex.image = img
        tex.extension = "REPEAT" if repeat else "EXTEND"
        if mapping_out is not None:
            nt.links.new(mapping_out, tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if emission is not None and emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        if alpha >= 0.99 and col_fp.endswith(("sign_police_crest.png", "sign_police_emblem.png", "mat_new.png", "church_lamu_medallion.png")):
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
            mat.blend_method = "CLIP"
        elif alpha < 0.99:
            bsdf.inputs["Alpha"].default_value = alpha
            mat.blend_method = "BLEND"

    rough_fp = _resolve(roughness_path)
    if rough_fp:
        rtex = nt.nodes.new("ShaderNodeTexImage")
        rimg = bpy.data.images.load(rough_fp, check_existing=True)
        try:
            rimg.colorspace_settings.name = "Non-Color"
        except Exception:
            pass
        rimg.pack()
        rtex.image = rimg
        rtex.extension = "REPEAT" if repeat else "EXTEND"
        if mapping_out is not None:
            nt.links.new(mapping_out, rtex.inputs["Vector"])
        nt.links.new(rtex.outputs["Color"], bsdf.inputs["Roughness"])

    norm_fp = _resolve(normal_path)
    if norm_fp:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        nimg = bpy.data.images.load(norm_fp, check_existing=True)
        try:
            nimg.colorspace_settings.name = "Non-Color"
        except Exception:
            pass
        nimg.pack()
        ntex.image = nimg
        ntex.extension = "REPEAT" if repeat else "EXTEND"
        if mapping_out is not None:
            nt.links.new(mapping_out, ntex.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def _apply_common(obj, name, mat=None, col=None, parent=None, smooth=True, rot_y=0.0, rot_xyz=None):
    obj.name = name
    if mat is not None:
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)
    set_smooth(obj, smooth)
    if rot_xyz is not None:
        # rot_xyz in Three.js-friendly order converted intuitively (rx, ry, rz)
        obj.rotation_euler = Euler((rot_xyz[0], -rot_xyz[2], rot_xyz[1]), "XYZ")
    elif rot_y != 0.0:
        obj.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    if parent is not None:
        obj.parent = parent
    link_obj(obj, col)
    return obj


def add_empty(name, pos=(0, 0, 0), col=None, parent=None, rot_y=0.0):
    empty = bpy.data.objects.new(name, None)
    empty.location = t2b(*pos)
    if rot_y != 0.0:
        empty.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    if parent is not None:
        empty.parent = parent
    link_obj(empty, col)
    return empty


def add_box(name, pos, size, mat=None, col=None, parent=None, rot_y=0.0, rot_xyz=None, bevel=0.0):
    """Create a box centered at Three.js pos=(x,y,z) with size=(sx,sy,sz)."""
    sx, sy, sz = size
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=t2b(*pos))
    obj = bpy.context.active_object
    obj.scale = (sx, sz, sy)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="Bevel")
    return _apply_common(obj, name, mat, col, parent, smooth=(bevel > 0.0), rot_y=rot_y, rot_xyz=rot_xyz)


def add_cyl(name, pos, radius, height, mat=None, verts=20, radius_top=None, col=None, parent=None, rot_y=0.0, rot_xyz=None, smooth=True):
    r2 = radius if radius_top is None else radius_top
    bpy.ops.mesh.primitive_cone_add(
        vertices=verts, radius1=radius, radius2=r2, depth=height, location=t2b(*pos)
    )
    obj = bpy.context.active_object
    return _apply_common(obj, name, mat, col, parent, smooth=smooth, rot_y=rot_y, rot_xyz=rot_xyz)


def add_sphere(name, pos, radius, mat=None, segs=18, rings=12, scale=(1, 1, 1), col=None, parent=None, rot_y=0.0, rot_xyz=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=t2b(*pos))
    obj = bpy.context.active_object
    if scale != (1, 1, 1):
        obj.scale = (scale[0], scale[2], scale[1])
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _apply_common(obj, name, mat, col, parent, smooth=True, rot_y=rot_y, rot_xyz=rot_xyz)


def add_torus(name, pos, major_r, minor_r, mat=None, major_seg=24, minor_seg=10, col=None, parent=None, rot_x=0.0, rot_y=0.0, rot_z=0.0):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=major_seg,
        minor_segments=minor_seg,
        major_radius=major_r,
        minor_radius=minor_r,
        location=t2b(*pos),
    )
    obj = bpy.context.active_object
    return _apply_common(obj, name, mat, col, parent, smooth=True, rot_xyz=(rot_x, rot_y, rot_z))


def add_sign_plane(name, pos, width, height, mat, rot_y=0.0, rot_x=0.0, col=None, parent=None):
    """Create a UV-mapped vertical plane facing +Z in Three.js (south/camera) with exact upright UVs."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=t2b(*pos))
    obj = bpy.context.active_object
    obj.scale = (width, height, 1.0)
    # Plane starts in XY facing +Z in Blender (which is +Y up in Three.js).
    # Rotate +90° around X so it stands vertically facing -Y in Blender (+Z in Three.js)!
    obj.rotation_euler = Euler((math.pi / 2.0 + rot_x, 0.0, rot_y), "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _apply_common(obj, name, mat, col, parent, smooth=False)


def add_floor_plane(name, pos, width, depth, mat, col=None, parent=None, rot_y=0.0):
    """Horizontal UV-mapped plane at Three.js pos=(x,y,z) facing +Y up."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=t2b(*pos))
    obj = bpy.context.active_object
    obj.scale = (width, depth, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _apply_common(obj, name, mat, col, parent, smooth=False, rot_y=rot_y)


def add_arch_door(name, pos, width, height, frame_mat, door_mat, gold_mat=None, col=None, parent=None, rot_y=0.0):
    """Stylized arched wooden door facing +Z in Three.js."""
    grp = add_empty(name, pos, col, parent)
    grp.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    # Frame pillars
    add_box(f"{name}_fl", (-width * 0.5, height * 0.34, 0.06), (0.18, height * 0.68, 0.16), frame_mat, col, grp, bevel=0.03)
    add_box(f"{name}_fr", (width * 0.5, height * 0.34, 0.06), (0.18, height * 0.68, 0.16), frame_mat, col, grp, bevel=0.03)
    # Arch frame torus half
    arch_r = width * 0.5
    for i in range(9):
        a = math.pi * i / 8.0
        px = math.cos(a) * arch_r
        py = height * 0.68 + math.sin(a) * arch_r * 0.62
        add_sphere(f"{name}_fa{i}", (px, py, 0.06), 0.11, frame_mat, segs=10, rings=8, col=col, parent=grp)
    # Door panel (slightly recessed behind arch trim to avoid coplanar Z-fighting)
    add_box(f"{name}_panel", (0.0, height * 0.34, 0.0), (width - 0.14, height * 0.68, 0.10), door_mat, col, grp)
    add_cyl(f"{name}_top", (0.0, height * 0.68, -0.008), arch_r - 0.08, 0.084, door_mat, verts=18, col=col, parent=grp, rot_xyz=(math.pi / 2.0, 0, 0))
    # Squash arch disc vertically (after 90deg X rot, local Y is vertical)
    top = bpy.data.objects.get(f"{name}_top")
    if top:
        top.scale = (1.0, 0.62, 1.0)
    # Center double-door seam + brass handles
    if gold_mat:
        add_box(f"{name}_seam", (0.0, height * 0.42, 0.055), (0.04, height * 0.80, 0.02), frame_mat, col, grp)
        add_sphere(f"{name}_h1", (-0.14, height * 0.36, 0.09), 0.06, gold_mat, segs=10, rings=8, col=col, parent=grp)
        add_sphere(f"{name}_h2", (0.14, height * 0.36, 0.09), 0.06, gold_mat, segs=10, rings=8, col=col, parent=grp)
    return grp


def add_cross_3d(name, pos, size, mat, col=None, parent=None, rot_y=0.0):
    grp = add_empty(name, pos, col, parent)
    grp.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    add_box(f"{name}_v", (0, 0, 0), (size * 0.28, size, size * 0.24), mat, col, grp, bevel=0.03)
    add_box(f"{name}_h", (0, size * 0.16, 0), (size * 0.78, size * 0.26, size * 0.19), mat, col, grp, bevel=0.03)
    return grp


def add_star_3d(name, pos, radius, mat, col=None, parent=None, rot_xyz=(0, 0, 0)):
    """Chunky cartoon 5-point star."""
    mesh = bpy.data.meshes.new(name)
    verts = [(0, 0.08 * radius, 0), (0, -0.08 * radius, 0)]  # top & bottom apex in Blender Z
    ring = []
    for i in range(10):
        a = i * math.pi / 5.0 - math.pi / 2.0
        r = radius if i % 2 == 0 else radius * 0.45
        ring.append((math.cos(a) * r, 0.0, math.sin(a) * r))
    verts = [(0, -0.22 * radius, 0), (0, 0.22 * radius, 0)] + ring
    faces = []
    for i in range(10):
        n = 2 + (i + 1) % 10
        c = 2 + i
        faces.append((0, n, c))
        faces.append((1, c, n))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    return _apply_common(obj, name, mat, col, parent, smooth=False, rot_xyz=rot_xyz)


def add_heart_3d(name, pos, size, mat, col=None, parent=None, rot_y=0.0):
    grp = add_empty(name, pos, col, parent)
    grp.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    add_sphere(f"{name}_l", (-size * 0.26, size * 0.16, 0), size * 0.34, mat, segs=12, rings=10, scale=(1, 1, 0.55), col=col, parent=grp)
    add_sphere(f"{name}_r", (size * 0.26, size * 0.16, 0), size * 0.34, mat, segs=12, rings=10, scale=(1, 1, 0.55), col=col, parent=grp)
    add_cyl(f"{name}_b", (0, -size * 0.14, 0), size * 0.46, size * 0.62, mat, verts=14, radius_top=0.02, col=col, parent=grp, rot_xyz=(0, 0, math.pi))
    bot = bpy.data.objects.get(f"{name}_b")
    if bot:
        bot.scale = (1.1, 0.55, 1.0)
    return grp


def add_mushroom_stool(name, pos, cap_mat, stem_mat, scale=1.0, col=None, parent=None):
    grp = add_empty(name, pos, col, parent)
    add_cyl(f"{name}_stem", (0, 0.24 * scale, 0), 0.22 * scale, 0.48 * scale, stem_mat, verts=12, radius_top=0.18 * scale, col=col, parent=grp)
    add_sphere(f"{name}_cap", (0, 0.48 * scale, 0), 0.42 * scale, cap_mat, segs=16, rings=10, scale=(1.0, 0.45, 1.0), col=col, parent=grp)
    return grp


def add_tree(name, pos, trunk_mat, leaf_mat, leaf_mat2=None, scale=1.0, col=None, parent=None, flower_mat=None):
    grp = add_empty(name, pos, col, parent)
    # Flared storybook trunk with root collar
    add_cyl(f"{name}_root", (0, 0.35 * scale, 0), 0.72 * scale, 0.70 * scale, trunk_mat, verts=10, radius_top=0.52 * scale, col=col, parent=grp)
    add_cyl(f"{name}_trunk", (0, 1.85 * scale, 0), 0.54 * scale, 3.4 * scale, trunk_mat, verts=10, radius_top=0.32 * scale, col=col, parent=grp)
    m2 = leaf_mat2 or leaf_mat
    blobs = [
        (0.0, 4.15, 0.0, 1.72, leaf_mat),
        (-1.28, 3.45, 0.45, 1.28, m2),
        (1.22, 3.55, -0.25, 1.32, leaf_mat),
        (0.38, 3.85, 1.12, 1.18, m2),
        (-0.42, 4.78, -0.45, 1.22, m2),
        (0.75, 4.55, 0.35, 1.05, leaf_mat),
        (-0.65, 3.55, -0.95, 1.12, leaf_mat),
    ]
    for i, (bx, by, bz, br, bm) in enumerate(blobs):
        add_sphere(f"{name}_lf{i}", (bx * scale, by * scale, bz * scale), br * scale, bm, segs=10, rings=7, scale=(1.12, 0.84, 1.06), col=col, parent=grp)
    if flower_mat is not None:
        for i, (fx, fy, fz) in enumerate([(-1.1, 3.6, 1.35), (0.85, 4.1, 1.3), (-0.25, 4.9, 0.68), (1.35, 3.7, 0.55)]):
            add_sphere(f"{name}_bl{i}", (fx * scale, fy * scale, fz * scale), 0.22 * scale, flower_mat, segs=7, rings=5, col=col, parent=grp)
    return grp


def add_uv_disc(name, pos, radius, mat, segs=36, col=None, parent=None, rot_y=0.0):
    """Flat circular UV-mapped disc facing +Y in Three.js (zero alpha needed for circular rugs/medallions!)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    center = bm.verts.new((0.0, 0.0, 0.0))
    ring = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ring.append(bm.verts.new((math.cos(a) * radius, math.sin(a) * radius, 0.0)))
    for i in range(segs):
        ni = (i + 1) % segs
        f = bm.faces.new((center, ring[i], ring[ni]))
        a0 = 2.0 * math.pi * i / segs
        a1 = 2.0 * math.pi * ni / segs
        f.loops[0][uv_layer].uv = (0.5, 0.5)
        f.loops[1][uv_layer].uv = (0.5 + 0.5 * math.cos(a0), 0.5 + 0.5 * math.sin(a0))
        f.loops[2][uv_layer].uv = (0.5 + 0.5 * math.cos(a1), 0.5 + 0.5 * math.sin(a1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    return _apply_common(obj, name, mat, col, parent, smooth=False, rot_y=rot_y)


def add_stone_balustrade(
    name, p0, p1, height=0.92, mat_stone=None, mat_cap=None, col=None, parent=None,
    end_posts=True, add_lamp_start=False, add_lamp_end=False, lamp_dark_mat=None, lamp_glow_mat=None,
):
    """Classic Mole's World rounded white/cream stone balustrade (merged balusters for tiny GLB size)."""
    grp = add_empty(name, p0, col, parent)
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    length = math.hypot(dx, dz)
    if length < 0.2:
        return grp
    ang = -math.atan2(dz, dx)
    grp.rotation_euler = Euler((0.0, 0.0, ang), "XYZ")
    cap_m = mat_cap or mat_stone

    # Chunky lower stone plinth curb & upper rounded coping rail
    add_box(f"{name}_plinth", (length * 0.5, 0.11, 0.0), (length, 0.22, 0.34), mat_stone, col, grp, bevel=0.04)
    add_box(f"{name}_rail", (length * 0.5, height, 0.0), (length + 0.06, 0.16, 0.36), cap_m, col, grp, bevel=0.06)

    # Turned vase balusters merged into ONE compact bmesh
    bal_prof = [(0.11, 0.20), (0.075, 0.32), (0.125, 0.52), (0.070, 0.72), (0.105, height - 0.06)]
    step = 0.54
    n_bal = max(1, int((length - 0.55) / step))
    bm = bmesh.new()
    segs = 8
    for bi in range(n_bal):
        bx = 0.35 + (length - 0.70) * (bi + 0.5) / float(n_bal)
        rings = []
        for r, y in bal_prof:
            ring = []
            for si in range(segs):
                a = math.tau * si / segs
                # Local Blender space: X=bx+cos*r, Y=sin*r, Z=y
                ring.append(bm.verts.new((bx + math.cos(a) * r, math.sin(a) * r, y)))
            rings.append(ring)
        for pi in range(len(bal_prof) - 1):
            for si in range(segs):
                sn = (si + 1) % segs
                bm.faces.new((rings[pi][si], rings[pi][sn], rings[pi + 1][sn], rings[pi + 1][si]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_balusters")
    bm.to_mesh(mesh)
    bm.free()
    bobj = bpy.data.objects.new(f"{name}_balusters", mesh)
    _apply_common(bobj, f"{name}_balusters", mat_stone, col, grp, smooth=True)

    # End stone finial pedestals (+ optional warm glowing globe lamps!)
    if end_posts:
        for tag, px, has_lamp in (("s", 0.0, add_lamp_start), ("e", length, add_lamp_end)):
            add_box(f"{name}_post_{tag}", (px, height * 0.54, 0.0), (0.44, height * 1.08, 0.44), mat_stone, col, grp, bevel=0.05)
            add_box(f"{name}_pcap_{tag}", (px, height * 1.12, 0.0), (0.52, 0.12, 0.52), cap_m, col, grp, bevel=0.04)
            if has_lamp and lamp_glow_mat is not None:
                ld = lamp_dark_mat or cap_m
                add_cyl(f"{name}_lneck_{tag}", (px, height * 1.24, 0.0), 0.10, 0.18, ld, verts=8, radius_top=0.07, col=col, parent=grp)
                add_sphere(f"{name}_lglobe_{tag}", (px, height * 1.48, 0.0), 0.24, lamp_glow_mat, segs=12, rings=8, col=col, parent=grp)
                add_cyl(f"{name}_lhat_{tag}", (px, height * 1.72, 0.0), 0.20, 0.14, ld, verts=10, radius_top=0.03, col=col, parent=grp)
            else:
                add_sphere(f"{name}_fin_{tag}", (px, height * 1.32, 0.0), 0.17, cap_m, segs=10, rings=8, col=col, parent=grp)
    return grp


def add_streetlamp(name, pos, dark_mat, glow_mat, height=3.8, scale=1.0, col=None, parent=None, accent_mat=None, bulb_name=None):
    """Ornate dark-iron Mole streetlamp with warm glowing hexagonal amber lantern."""
    grp = add_empty(name, pos, col, parent)
    s = scale
    h = height * s
    add_cyl(f"{name}_base", (0, 0.22 * s, 0), 0.28 * s, 0.44 * s, dark_mat, verts=10, radius_top=0.16 * s, col=col, parent=grp)
    add_torus(f"{name}_ring", (0, 0.45 * s, 0), 0.18 * s, 0.05 * s, accent_mat or dark_mat, major_seg=12, minor_seg=6, col=col, parent=grp)
    add_cyl(f"{name}_pole", (0, h * 0.5, 0), 0.11 * s, h, dark_mat, verts=10, radius_top=0.075 * s, col=col, parent=grp)
    add_torus(f"{name}_collar", (0, h - 0.12 * s, 0), 0.18 * s, 0.05 * s, accent_mat or dark_mat, major_seg=12, minor_seg=6, col=col, parent=grp)
    # Hexagonal glowing lantern glass (optional named lamp_bulb_* for dusk/night brightening!)
    bname = bulb_name or f"{name}_glass"
    add_cyl(bname, (0, h + 0.26 * s, 0), 0.24 * s, 0.54 * s, glow_mat, verts=6, radius_top=0.31 * s, col=col, parent=grp, smooth=False)
    # Pointed iron lantern hood & finial
    add_cyl(f"{name}_hood", (0, h + 0.68 * s, 0), 0.38 * s, 0.34 * s, dark_mat, verts=6, radius_top=0.04 * s, col=col, parent=grp, smooth=False)
    add_sphere(f"{name}_tip", (0, h + 0.88 * s, 0), 0.07 * s, accent_mat or dark_mat, segs=8, rings=6, col=col, parent=grp)
    return grp


def add_wall_z(
    name, x0, x1, z_center, y0, y1, thickness, openings,
    mat_ext, mat_int=None, ext_dir=1, col=None, parent=None,
):
    """Build a solid wall along X (at constant Z) with genuine 100% open cutouts for doors & windows.
    openings: list of (ox0, ox1, oy0, oy1) tuples in local/world coordinates along X and Y.
    ext_dir: +1 if exterior faces +Z (front wall), -1 if exterior faces -Z (back wall).
    """
    ops = sorted(openings or [], key=lambda o: o[0])
    pieces = []
    cur_x = x0
    for ox0, ox1, oy0, oy1 in ops:
        if ox0 > cur_x + 1e-3:
            pieces.append((cur_x, ox0, y0, y1))
        if oy0 > y0 + 1e-3:
            pieces.append((ox0, ox1, y0, oy0))
        if oy1 < y1 - 1e-3:
            pieces.append((ox0, ox1, oy1, y1))
        cur_x = ox1
    if cur_x < x1 - 1e-3:
        pieces.append((cur_x, x1, y0, y1))

    for i, (px0, px1, py0, py1) in enumerate(pieces):
        pw = px1 - px0
        ph = py1 - py0
        if pw < 1e-3 or ph < 1e-3:
            continue
        cx = (px0 + px1) * 0.5
        cy = (py0 + py1) * 0.5
        if mat_int is None or mat_int == mat_ext:
            add_box(f"{name}_p{i}", (cx, cy, z_center), (pw, ph, thickness), mat_ext, col, parent)
        else:
            t_ext = thickness * 0.54
            t_int = thickness * 0.44
            z_ext = z_center + ext_dir * (thickness * 0.5 - t_ext * 0.5)
            z_int = z_center - ext_dir * (thickness * 0.5 - t_int * 0.5)
            add_box(f"{name}_pe{i}", (cx, cy, z_ext), (pw, ph, t_ext), mat_ext, col, parent)
            add_box(f"{name}_pi{i}", (cx, cy, z_int), (pw, ph, t_int), mat_int, col, parent)


def add_wall_x(
    name, x_center, z0, z1, y0, y1, thickness, openings,
    mat_ext, mat_int=None, ext_dir=1, col=None, parent=None,
):
    """Build a solid wall along Z (at constant X) with genuine 100% open cutouts for doors & windows.
    openings: list of (oz0, oz1, oy0, oy1) tuples in local/world coordinates along Z and Y.
    ext_dir: +1 if exterior faces +X (right wall), -1 if exterior faces -X (left wall).
    """
    ops = sorted(openings or [], key=lambda o: o[0])
    pieces = []
    cur_z = z0
    for oz0, oz1, oy0, oy1 in ops:
        if oz0 > cur_z + 1e-3:
            pieces.append((cur_z, oz0, y0, y1))
        if oy0 > y0 + 1e-3:
            pieces.append((oz0, oz1, y0, oy0))
        if oy1 < y1 - 1e-3:
            pieces.append((oz0, oz1, oy1, y1))
        cur_z = oz1
    if cur_z < z1 - 1e-3:
        pieces.append((cur_z, z1, y0, y1))

    for i, (pz0, pz1, py0, py1) in enumerate(pieces):
        pd = pz1 - pz0
        ph = py1 - py0
        if pd < 1e-3 or ph < 1e-3:
            continue
        cz = (pz0 + pz1) * 0.5
        cy = (py0 + py1) * 0.5
        if mat_int is None or mat_int == mat_ext:
            add_box(f"{name}_p{i}", (x_center, cy, cz), (thickness, ph, pd), mat_ext, col, parent)
        else:
            t_ext = thickness * 0.54
            t_int = thickness * 0.44
            x_ext = x_center + ext_dir * (thickness * 0.5 - t_ext * 0.5)
            x_int = x_center - ext_dir * (thickness * 0.5 - t_int * 0.5)
            add_box(f"{name}_pe{i}", (x_ext, cy, cz), (t_ext, ph, pd), mat_ext, col, parent)
            add_box(f"{name}_pi{i}", (x_int, cy, cz), (t_int, ph, pd), mat_int, col, parent)


def add_clear_window(
    name, pos, width, height, frame_mat, glass_mat, rot_y=0.0,
    mullions=(1, 1), depth=0.38, sill_mat=None, col=None, parent=None,
    textured_glass=False,
):
    """Real see-through 3D architectural window (hollow frame + mullions + transparent non-shadowing pane)."""
    grp = add_empty(name, pos, col, parent, rot_y=rot_y)
    ft = 0.09
    hw = width * 0.5
    hh = height * 0.5
    # Perimeter frame jambs, head & sill (non-overlapping corners -> zero Cycles black Z-fighting!)
    inner_w = max(0.1, width - ft * 2.0)
    inner_h = max(0.1, height - ft * 2.0)
    add_box(f"{name}_fl", (-hw + ft * 0.5, 0.0, 0.0), (ft, height, depth), frame_mat, col, grp)
    add_box(f"{name}_fr", (hw - ft * 0.5, 0.0, 0.0), (ft, height, depth), frame_mat, col, grp)
    add_box(f"{name}_ft", (0.0, hh - ft * 0.5, 0.0), (inner_w, ft, depth), frame_mat, col, grp)
    add_box(f"{name}_fb", (0.0, -hh + ft * 0.5, 0.0), (inner_w, ft, depth), frame_mat, col, grp)
    if sill_mat is not None:
        add_box(f"{name}_sill", (0.0, -hh - 0.055, 0.06), (width + 0.22, 0.09, depth + 0.18), sill_mat, col, grp, bevel=0.02)
    # Interior mullion crossbars (slightly different depths so v & h bars never coplanar-clip!)
    mv, mh = mullions
    for vi in range(1, mv + 1):
        mx = -inner_w * 0.5 + inner_w * (vi / float(mv + 1))
        add_box(f"{name}_mv{vi}", (mx, 0.0, 0.0), (0.055, inner_h - 0.004, 0.082), frame_mat, col, grp)
    for hi in range(1, mh + 1):
        my = -inner_h * 0.5 + inner_h * (hi / float(mh + 1))
        add_box(f"{name}_mh{hi}", (0.0, my, 0.0), (inner_w - 0.004, 0.055, 0.072), frame_mat, col, grp)
    # Transparent glass pane (NEVER casts opaque shadow so outdoor sunlight streams indoors!)
    if textured_glass:
        pane = add_sign_plane(f"glass_{name}", (0.0, 0.0, 0.0), inner_w, inner_h, glass_mat, col=col, parent=grp)
    else:
        pane = add_box(f"glass_{name}", (0.0, 0.0, 0.0), (inner_w, inner_h, 0.028), glass_mat, col, grp)
    pane.visible_shadow = False
    return grp


def add_hinged_door(
    name, hinge_pos, width, height, hinge_side, frame_mat, door_mat,
    gold_mat=None, glass_mat=None, round_win=False, multi_pane=False,
    thickness=0.10, col=None, parent=None,
):
    """Real hinged 3D door leaf pivoted cleanly at its hinge edge (hinge_side='left' or 'right').
    Swings cleanly when rotating Empty around Y (Three.js) / Z (Blender)!
    """
    piv = add_empty(name, hinge_pos, col, parent)
    sgn = 1.0 if hinge_side == "left" else -1.0
    cx = sgn * width * 0.5
    h_clear = height - 0.04
    cy = 0.02 + h_clear * 0.5
    hx = sgn * (width - 0.16)  # Handle near latch edge

    if multi_pane and glass_mat is not None:
        # Timber perimeter frame + transparent glass panes + muntins (non-overlapping corners!)
        st = 0.11
        gw = max(0.15, width - st * 2.0)
        add_box(f"{name}_sl", (sgn * st * 0.5, cy, 0.0), (st, h_clear, thickness), frame_mat, col, piv)
        add_box(f"{name}_sr", (sgn * (width - st * 0.5), cy, 0.0), (st, h_clear, thickness), frame_mat, col, piv)
        add_box(f"{name}_bot", (cx, 0.28, 0.0), (gw, 0.52, thickness), frame_mat, col, piv)
        add_box(f"{name}_top", (cx, height - 0.12, 0.0), (gw, 0.16, thickness), frame_mat, col, piv)
        gh = max(0.25, h_clear - 0.68)
        gcy = 0.54 + gh * 0.5
        for ry in (0.95, 1.45, 1.95):
            if ry < height - 0.24:
                add_box(f"{name}_mh_{ry:.2f}", (cx, ry, 0.0), (gw - 0.004, 0.055, thickness * 0.68), frame_mat, col, piv)
        add_box(f"{name}_mv", (cx, gcy, 0.0), (0.055, gh - 0.004, thickness * 0.76), frame_mat, col, piv)
        pane = add_box(f"glass_{name}", (cx, gcy, 0.0), (gw, gh, 0.024), glass_mat, col, piv)
        pane.visible_shadow = False
    elif round_win and glass_mat is not None:
        # Press-style wooden door with real see-through upper window cutout!
        win_y0, win_y1 = height * 0.50, height * 0.84
        win_w = width * 0.54
        side_w = (width - win_w) * 0.5
        add_box(f"{name}_low", (cx, 0.02 + (win_y0 - 0.02) * 0.5, 0.0), (width, win_y0 - 0.02, thickness), door_mat, col, piv)
        add_box(f"{name}_hi", (cx, win_y1 + (height - 0.02 - win_y1) * 0.5, 0.0), (width, height - 0.02 - win_y1, thickness), door_mat, col, piv)
        add_box(f"{name}_sl", (sgn * side_w * 0.5, (win_y0 + win_y1) * 0.5, 0.0), (side_w, win_y1 - win_y0, thickness), door_mat, col, piv)
        add_box(f"{name}_sr", (sgn * (width - side_w * 0.5), (win_y0 + win_y1) * 0.5, 0.0), (side_w, win_y1 - win_y0, thickness), door_mat, col, piv)
        wy = (win_y0 + win_y1) * 0.5
        add_box(f"{name}_wmv", (cx, wy, 0.0), (0.05, win_y1 - win_y0 - 0.004, thickness * 0.86), frame_mat, col, piv)
        add_box(f"{name}_wmh", (cx, wy, 0.0), (win_w - 0.004, 0.05, thickness * 0.76), frame_mat, col, piv)
        pane = add_box(f"glass_{name}", (cx, wy, 0.0), (win_w, win_y1 - win_y0, 0.024), glass_mat, col, piv)
        pane.visible_shadow = False
        add_box(f"{name}_trim_b", (cx, 0.14, 0.0), (width + 0.02, 0.12, thickness + 0.03), frame_mat, col, piv)
    else:
        # Solid sculpted wood door with recessed plank rails & border stiles (non-overlapping!)
        add_box(f"{name}_leaf", (cx, cy, 0.0), (width, h_clear, thickness), door_mat, col, piv)
        for ry in (0.12, height * 0.50, height - 0.12):
            add_box(f"{name}_rail_{ry:.2f}", (cx, ry, 0.0), (width - 0.21, 0.10, thickness + 0.028), frame_mat, col, piv)
        add_box(f"{name}_stile_h", (sgn * 0.05, cy, 0.0), (0.10, h_clear, thickness + 0.032), frame_mat, col, piv)
        add_box(f"{name}_stile_l", (sgn * (width - 0.05), cy, 0.0), (0.10, h_clear, thickness + 0.032), frame_mat, col, piv)

    # Double-sided brass door handles (visible from BOTH outside and inside!)
    if gold_mat is not None:
        hy = min(1.08, height * 0.44)
        add_sphere(f"{name}_hf", (hx, hy, thickness * 0.5 + 0.05), 0.065, gold_mat, segs=8, rings=6, col=col, parent=piv)
        add_sphere(f"{name}_hb", (hx, hy, -(thickness * 0.5 + 0.05)), 0.065, gold_mat, segs=8, rings=6, col=col, parent=piv)
    return piv


def add_park_bench(name, pos, wood_mat, dark_mat, rot_y=0.0, col=None, parent=None):
    """Cozy carved slatted wooden park bench with dark iron legs & armrests."""
    grp = add_empty(name, pos, col, parent, rot_y=rot_y)
    # Slatted seat & backrest
    for sz in (-0.18, 0.0, 0.18):
        add_box(f"{name}_seat_{sz:.2f}", (0, 0.48, sz), (1.75, 0.07, 0.14), wood_mat, col, grp, bevel=0.02)
    for by, bz in ((0.76, -0.32), (0.98, -0.37)):
        add_box(f"{name}_back_{by:.2f}", (0, by, bz), (1.75, 0.15, 0.07), wood_mat, col, grp, rot_xyz=(-0.18, 0, 0), bevel=0.02)
    # Cast-iron side frames & legs
    for sx in (-0.72, 0.72):
        add_box(f"{name}_legf_{sx:.1f}", (sx, 0.24, 0.20), (0.09, 0.48, 0.09), dark_mat, col, grp)
        add_box(f"{name}_legb_{sx:.1f}", (sx, 0.52, -0.30), (0.09, 1.04, 0.09), dark_mat, col, grp, rot_xyz=(-0.12, 0, 0))
        add_box(f"{name}_arm_{sx:.1f}", (sx, 0.68, -0.02), (0.10, 0.07, 0.58), dark_mat, col, grp, bevel=0.02)
    return grp


def add_flower_planter(name, pos, stone_mat, leaf_mat, flower_mats, radius=0.62, col=None, parent=None, seed=1):
    """Carved round stone planter overflowing with leafy greenery and bright cartoon blossoms."""
    rng = random.Random(seed)
    grp = add_empty(name, pos, col, parent)
    add_cyl(f"{name}_pot", (0, 0.26, 0), radius * 0.85, 0.52, stone_mat, verts=14, radius_top=radius, col=col, parent=grp)
    add_torus(f"{name}_rim", (0, 0.52, 0), radius, 0.08, stone_mat, major_seg=16, minor_seg=6, col=col, parent=grp)
    add_leaf_cluster(f"{name}_leaves", (0, 0.64, 0), 14, (radius * 0.82, 0.28, radius * 0.82), 0.28, leaf_mat, col, grp, seed=seed)
    # Merged round blossoms per color? Only 5-7 tiny spheres -> fast & crisp
    for i in range(6):
        a = i * math.tau / 6.0 + rng.uniform(-0.2, 0.2)
        rr = radius * rng.uniform(0.22, 0.68)
        fx, fz = math.cos(a) * rr, math.sin(a) * rr
        fy = 0.78 + rng.uniform(0.0, 0.16)
        add_sphere(f"{name}_fl_{i}", (fx, fy, fz), 0.13, flower_mats[i % len(flower_mats)], segs=8, rings=6, col=col, parent=grp)
    return grp


def add_bunting_garland(
    name, p0, p1, sag, flag_count, cable_mat, flag_mats,
    flag_w=0.42, flag_h=0.58, col=None, parent=None, add_bulbs=False, bulb_mat=None,
):
    """Graceful catenary string of colorful triangular pennant flags (compact merged bmesh per color!)."""
    grp = add_empty(name, (0, 0, 0), col, parent)
    v0 = Vector(p0)
    v1 = Vector(p1)
    span = v1 - v0
    horiz = Vector((span.x, 0.0, span.z))
    if horiz.length < 1e-4:
        return grp
    tangent = horiz.normalized()
    # Normal perpendicular to garland in XZ plane (for subtle thickness)
    perp = Vector((-tangent.z, 0.0, tangent.x))

    # 1. Catenary rope/cable mesh (thin 4-sided tube)
    bm_c = bmesh.new()
    segs = max(14, flag_count * 2)
    r_c = 0.025
    rings = []
    for i in range(segs + 1):
        t = i / float(segs)
        pt = v0.lerp(v1, t)
        pt.y -= 4.0 * sag * t * (1.0 - t)
        bpt = Vector(t2b(pt.x, pt.y, pt.z))
        # Build 4 verts around cross-section in Blender space
        p_bl = Vector(t2b(perp.x, 0.0, perp.z))
        u_bl = Vector((0.0, 0.0, 1.0))
        rings.append([
            bm_c.verts.new(bpt + p_bl * r_c),
            bm_c.verts.new(bpt + u_bl * r_c),
            bm_c.verts.new(bpt - p_bl * r_c),
            bm_c.verts.new(bpt - u_bl * r_c),
        ])
    for i in range(segs):
        for k in range(4):
            kn = (k + 1) % 4
            bm_c.faces.new((rings[i][k], rings[i][kn], rings[i + 1][kn], rings[i + 1][k]))
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    mc = bpy.data.meshes.new(f"{name}_cable")
    bm_c.to_mesh(mc)
    bm_c.free()
    _apply_common(bpy.data.objects.new(f"{name}_cable", mc), f"{name}_cable", cable_mat, col, grp, smooth=False)

    # 2. Triangular pennant flags merged by color
    n_cols = len(flag_mats)
    bms = [bmesh.new() for _ in range(n_cols)]
    for fi in range(flag_count):
        t = (fi + 0.5) / float(flag_count)
        pt = v0.lerp(v1, t)
        pt.y -= 4.0 * sag * t * (1.0 - t)
        # Slope tangent at t
        dy_dt = (v1.y - v0.y) - 4.0 * sag * (1.0 - 2.0 * t)
        t_vec = Vector((span.x, dy_dt, span.z)).normalized()
        a_pt = pt - t_vec * (flag_w * 0.46)
        b_pt = pt + t_vec * (flag_w * 0.46)
        # Slight breeze flutter perpendicular to string
        flutter = math.sin(fi * 1.3) * 0.08
        tip_pt = pt + Vector((0.0, -flag_h, 0.0)) + perp * flutter
        bm = bms[fi % n_cols]
        va = bm.verts.new(t2b(a_pt.x, a_pt.y, a_pt.z))
        vb = bm.verts.new(t2b(b_pt.x, b_pt.y, b_pt.z))
        vc = bm.verts.new(t2b(tip_pt.x, tip_pt.y, tip_pt.z))
        bm.faces.new((va, vb, vc))
    for ci, bm in enumerate(bms):
        if len(bm.faces) > 0:
            bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.024)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mf = bpy.data.meshes.new(f"{name}_flags_{ci}")
            bm.to_mesh(mf)
            _apply_common(bpy.data.objects.new(f"{name}_flags_{ci}", mf), f"{name}_flags_{ci}", flag_mats[ci], col, grp, smooth=False)
        bm.free()

    # 3. Optional fairy-light glowing bulbs
    if add_bulbs and bulb_mat is not None:
        for bi in range(0, flag_count + 1, 2):
            t = bi / float(flag_count)
            pt = v0.lerp(v1, t)
            pt.y -= 4.0 * sag * t * (1.0 - t) + 0.06
            add_sphere(f"{name}_bulb_{bi}", (pt.x, pt.y, pt.z), 0.075, bulb_mat, segs=8, rings=6, col=col, parent=grp)
    return grp


def add_sunbeam_shaft(name, top_pos, bot_pos, top_w, bot_w, mat, col=None, parent=None, depth_scale=0.35):
    """Slanted gossamer translucent golden sunbeam light shaft (single-layer so zero double-alpha washout!)."""
    bm = bmesh.new()
    tx, ty, tz = top_pos
    bx, by, bz = bot_pos
    tw, bw = top_w * 0.5, bot_w * 0.5
    # Determine horizontal perpendicular width axis in XZ plane
    dx, dz = bx - tx, bz - tz
    horiz_len = math.hypot(dx, dz)
    if horiz_len > 1e-4:
        px, pz = -dz / horiz_len, dx / horiz_len
    else:
        px, pz = 1.0, 0.0
    v0 = bm.verts.new(t2b(tx - px * tw, ty, tz - pz * tw))
    v1 = bm.verts.new(t2b(tx + px * tw, ty, tz + pz * tw))
    v2 = bm.verts.new(t2b(bx + px * bw, by, bz + pz * bw))
    v3 = bm.verts.new(t2b(bx - px * bw, by, bz - pz * bw))
    bm.faces.new((v0, v1, v2, v3))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    _apply_common(obj, name, mat, col, parent, smooth=False)
    obj.visible_shadow = False
    return obj


def add_lathe(
    name, pos, profile_ry, mat=None, segs=18, col=None, parent=None,
    rot_y=0.0, rot_xyz=None, smooth=True, rib_amp=0.0, rib_count=8,
    scale_xyz=(1.0, 1.0, 1.0), uv_tiles=(1.0, 1.0),
):
    """Revolved bmesh solid around Y-up axis from list of (radius, y) pairs with clean cylindrical UVs."""
    bm = bmesh.new()
    rings = []
    n_prof = len(profile_ry)
    sx, sy, sz = scale_xyz
    for pi, (r, y) in enumerate(profile_ry):
        ring = []
        r_eff = max(r, 0.001)
        for si in range(segs):
            ang = 2.0 * math.pi * si / segs
            rib = 1.0 + rib_amp * math.cos(ang * rib_count) if rib_amp > 0.0 else 1.0
            vx = math.cos(ang) * r_eff * rib * sx
            vy = math.sin(ang) * r_eff * rib * sz
            vz = y * sy
            ring.append(bm.verts.new((vx, vy, vz)))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for pi in range(n_prof - 1):
        v0 = (pi / float(n_prof - 1)) * uv_tiles[1]
        v1 = ((pi + 1) / float(n_prof - 1)) * uv_tiles[1]
        for si in range(segs):
            sn = (si + 1) % segs
            u0 = (si / float(segs)) * uv_tiles[0]
            u1 = ((si + 1) / float(segs)) * uv_tiles[0]
            try:
                f = bm.faces.new((rings[pi][si], rings[pi][sn], rings[pi + 1][sn], rings[pi + 1][si]))
                f.loops[0][uv_layer].uv = (u0, v0)
                f.loops[1][uv_layer].uv = (u1, v0)
                f.loops[2][uv_layer].uv = (u1, v1)
                f.loops[3][uv_layer].uv = (u0, v1)
            except ValueError:
                pass
    # Cap bottom & top if open
    if profile_ry[0][0] > 0.002:
        try:
            bm.faces.new(list(reversed(rings[0])))
        except ValueError:
            pass
    if profile_ry[-1][0] > 0.002:
        try:
            bm.faces.new(rings[-1])
        except ValueError:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    return _apply_common(obj, name, mat, col, parent, smooth=smooth, rot_y=rot_y, rot_xyz=rot_xyz)


def add_curved_banner(name, pos, width, height, arch_rise, depth, mat_front, mat_body=None, segs=12, col=None, parent=None, rot_y=0.0):
    """Sculpted 3D arched ribbon board with upright UVs on front (+Z Three.js / -Y Blender) face."""
    # Front UV plane bent along arch
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    bot_v, top_v = [], []
    for i in range(segs + 1):
        u = i / float(segs)
        x = (u - 0.5) * width
        arch = math.sin(u * math.pi) * arch_rise
        bow = math.sin(u * math.pi) * 0.16
        # Blender space: X=x, Y=-(bow + depth/2 + 0.01), Z=arch +/- height/2
        bot_v.append(bm.verts.new((x, -(bow + depth * 0.5 + 0.015), arch - height * 0.5)))
        top_v.append(bm.verts.new((x, -(bow + depth * 0.5 + 0.015), arch + height * 0.5)))
    for i in range(segs):
        u0 = i / float(segs)
        u1 = (i + 1) / float(segs)
        f = bm.faces.new((bot_v[i], bot_v[i + 1], top_v[i + 1], top_v[i]))
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_front = bpy.data.meshes.new(f"{name}_face")
    bm.to_mesh(m_front)
    bm.free()
    grp = add_empty(name, pos, col, parent)
    grp.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    obj_f = bpy.data.objects.new(f"{name}_face", m_front)
    _apply_common(obj_f, f"{name}_face", mat_front, col, grp, smooth=True)

    # Thick 3D backing arch
    bm2 = bmesh.new()
    fb, ft, bb, bt = [], [], [], []
    pad = 0.06
    for i in range(segs + 1):
        u = i / float(segs)
        x = (u - 0.5) * (width + pad * 2)
        arch = math.sin(u * math.pi) * arch_rise
        bow = math.sin(u * math.pi) * 0.16
        h2 = height * 0.5 + pad
        fb.append(bm2.verts.new((x, -(bow + depth * 0.5), arch - h2)))
        ft.append(bm2.verts.new((x, -(bow + depth * 0.5), arch + h2)))
        bb.append(bm2.verts.new((x, -(bow - depth * 0.5), arch - h2)))
        bt.append(bm2.verts.new((x, -(bow - depth * 0.5), arch + h2)))
    for i in range(segs):
        bm2.faces.new((fb[i], fb[i + 1], ft[i + 1], ft[i]))
        bm2.faces.new((bb[i + 1], bb[i], bt[i], bt[i + 1]))
        bm2.faces.new((ft[i], ft[i + 1], bt[i + 1], bt[i]))
        bm2.faces.new((bb[i], bb[i + 1], fb[i + 1], fb[i]))
    bm2.faces.new((bb[0], fb[0], ft[0], bt[0]))
    bm2.faces.new((fb[-1], bb[-1], bt[-1], ft[-1]))
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    m_back = bpy.data.meshes.new(f"{name}_body")
    bm2.to_mesh(m_back)
    bm2.free()
    obj_b = bpy.data.objects.new(f"{name}_body", m_back)
    _apply_common(obj_b, f"{name}_body", mat_body or mat_front, col, grp, smooth=True)
    return grp


def add_ribbon_bow(name, pos, scale, mat, trim_mat=None, col=None, parent=None, rot_y=0.0):
    """Sculpted cartoon ribbon bow with center knot, twin puffed loops, and flowing notched tails."""
    grp = add_empty(name, pos, col, parent)
    grp.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    s = scale
    # Center knot
    add_sphere(f"{name}_knot", (0, 0, 0.05 * s), 0.22 * s, mat, segs=10, rings=8, scale=(1.0, 0.9, 0.7), col=col, parent=grp)
    # Left & right loops
    for side, sx in (("l", -1.0), ("r", 1.0)):
        add_sphere(f"{name}_loop_{side}", (sx * 0.44 * s, 0.08 * s, 0.0), 0.34 * s, mat, segs=12, rings=8, scale=(1.25, 0.78, 0.42), col=col, parent=grp, rot_xyz=(0, 0, sx * -0.25))
    # Twin flowing ribbon tails (bmesh strips with V-notch)
    bm = bmesh.new()
    for sx in (-1.0, 1.0):
        w = 0.24 * s
        pts = [
            (sx * 0.08 * s, 0.0, 0.02 * s),
            (sx * 0.24 * s, -0.45 * s, 0.06 * s),
            (sx * 0.40 * s, -0.95 * s, 0.0),
        ]
        rows = []
        for px, py, pz in pts:
            # Blender coords: (px, -pz, py)
            rows.append((
                bm.verts.new((px - w * 0.5, -pz, py)),
                bm.verts.new((px + w * 0.5, -pz, py)),
            ))
        for k in range(len(rows) - 1):
            bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
        # V-notch tip
        ex, ey, ez = pts[-1]
        v_l = bm.verts.new((ex - w * 0.52, -ez, ey - 0.22 * s))
        v_m = bm.verts.new((ex, -ez, ey - 0.06 * s))
        v_r = bm.verts.new((ex + w * 0.52, -ez, ey - 0.22 * s))
        bm.faces.new((rows[-1][0], v_m, v_l))
        bm.faces.new((rows[-1][0], rows[-1][1], v_m))
        bm.faces.new((rows[-1][1], v_r, v_m))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.06 * s)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_tails")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(f"{name}_tails", mesh)
    _apply_common(obj, f"{name}_tails", trim_mat or mat, col, grp, smooth=True)
    return grp


def add_leaf_cluster(name, pos, count, spread, leaf_size, mat, col=None, parent=None, seed=1, shape="bush"):
    """Single merged bmesh cluster of crisp cartoon diamond leaves (zero blob/egg look!)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for i in range(count):
        if shape == "garland_v":
            t = (i / float(max(1, count - 1))) - 0.5
            lx = rng.uniform(-spread[0], spread[0])
            ly = t * spread[1]
            lz = rng.uniform(-spread[2], spread[2])
        else:
            ang = rng.uniform(0, math.tau)
            r = math.sqrt(rng.uniform(0.05, 1.0))
            lx = math.cos(ang) * spread[0] * r
            ly = rng.uniform(-spread[1] * 0.4, spread[1] * 0.6)
            lz = math.sin(ang) * spread[2] * r
        ls = leaf_size * rng.uniform(0.75, 1.25)
        yaw = rng.uniform(0, math.tau)
        pitch = rng.uniform(-0.6, 0.7)
        rot = Euler((pitch, rng.uniform(-0.35, 0.35), yaw), "XYZ").to_matrix()
        # Compact 4-vert diamond leaf with subtle V-bend
        local_pts = [
            Vector((0.0, 0.0, 0.0)),
            Vector((-ls * 0.48, ls * 0.46, ls * 0.10)),
            Vector((0.0, ls * 1.15, -ls * 0.04)),
            Vector((ls * 0.48, ls * 0.46, ls * 0.10)),
        ]
        # Convert Three.js offset (lx, ly, lz) -> Blender (lx, -lz, ly)
        base = Vector((lx, -lz, ly))
        vs = [bm.verts.new(base + rot @ p) for p in local_pts]
        bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.03 * leaf_size)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    return _apply_common(obj, name, mat, col, parent, smooth=False)


def add_arch_molding(name, pos, width, rect_h, arch_h, depth, thickness, mat, segs=10, col=None, parent=None, rot_y=0.0):
    """Sculpted Gothic/rounded arch molding surround (side posts + curved arch) in a single mesh."""
    bm = bmesh.new()
    hw = width * 0.5
    t = thickness
    hd = depth * 0.5
    # Build polyline of inner & outer contour in XZ (Three.js XY -> Blender XZ)
    pts_in = [(-hw, 0.0), (-hw, rect_h)]
    pts_out = [(-hw - t, 0.0), (-hw - t, rect_h)]
    for i in range(1, segs):
        a = math.pi * (1.0 - i / float(segs))
        pts_in.append((math.cos(a) * hw, rect_h + math.sin(a) * arch_h))
        pts_out.append((math.cos(a) * (hw + t), rect_h + math.sin(a) * (arch_h + t)))
    pts_in += [(hw, rect_h), (hw, 0.0)]
    pts_out += [(hw + t, rect_h), (hw + t, 0.0)]

    n = len(pts_in)
    fi, fo, bi, bo = [], [], [], []
    for (ix, iz), (ox, oz) in zip(pts_in, pts_out):
        fi.append(bm.verts.new((ix, -hd, iz)))
        fo.append(bm.verts.new((ox, -hd, oz)))
        bi.append(bm.verts.new((ix, hd, iz)))
        bo.append(bm.verts.new((ox, hd, oz)))
    for i in range(n - 1):
        bm.faces.new((fo[i], fi[i], fi[i + 1], fo[i + 1]))
        bm.faces.new((bi[i], bo[i], bo[i + 1], bi[i + 1]))
        bm.faces.new((bo[i], fo[i], fo[i + 1], bo[i + 1]))
        bm.faces.new((fi[i], bi[i], bi[i + 1], fi[i + 1]))
    bm.faces.new((bi[0], fi[0], fo[0], bo[0]))
    bm.faces.new((fi[-1], bi[-1], bo[-1], fo[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    return _apply_common(obj, name, mat, col, parent, smooth=False, rot_y=rot_y)


def add_camera(name, pos, target, lens=32.0, col=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_end = 200.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = t2b(*pos)
    direction = Vector(t2b(*target)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj, col)
    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_sun(name, energy=3.0, color=(1.0, 0.96, 0.88), rot_deg=(48, 0, -28), col=None):
    ldata = bpy.data.lights.new(name, type="SUN")
    ldata.energy = energy
    ldata.color = color
    ldata.angle = math.radians(4.0)
    lobj = bpy.data.objects.new(name, ldata)
    lobj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    link_obj(lobj, col)
    return lobj


def add_area_light(name, pos, target, energy=120.0, color=(1.0, 0.95, 0.86), size=4.0, col=None):
    ldata = bpy.data.lights.new(name, type="AREA")
    ldata.energy = energy
    ldata.color = color
    ldata.size = size
    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = t2b(*pos)
    direction = Vector(t2b(*target)) - lobj.location
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(lobj, col)
    return lobj


def setup_world_sky(color=(0.48, 0.78, 0.98), strength=0.9):
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
        bg.inputs["Strength"].default_value = strength


def setup_cycles_render(res_x=960, res_y=560, samples=28):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.25


def render_to(filename):
    path = filename if os.path.isabs(filename) else os.path.join(RENDERS_DIR, filename)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered -> {path}")


def save_blend(filename):
    path = filename if os.path.isabs(filename) else os.path.join(SCENES_DIR, filename)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print(f"Saved blend -> {path}")


_PROTECTED_PREFIXES = ("anim_", "cutaway_", "interact_", "door_", "glass_", "water_", "lamp_bulb_")


def _has_protected_ancestor(obj):
    cur = obj
    while cur is not None:
        if cur.name.startswith(_PROTECTED_PREFIXES):
            return True
        cur = cur.parent
    return False


def _find_cutaway_ancestor(obj):
    cur = obj
    while cur is not None:
        if cur.name.startswith("cutaway_"):
            return cur
        if cur.name.startswith(("anim_", "interact_", "door_", "glass_", "water_", "lamp_bulb_")):
            return None
        cur = cur.parent
    return None


def _join_mesh_group(objs, new_name, vis_shadow, col=None, parent=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        o.select_set(True)
    active = objs[0]
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    if parent is None:
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    else:
        mw = active.matrix_world.copy()
        active.parent = parent
        active.matrix_world = mw
    active.name = new_name
    active.visible_shadow = vis_shadow
    if col is not None:
        link_obj(active, col)


def merge_static_by_material(col=None):
    """Merge non-protected static meshes by material AND compact each cutaway_* group internally."""
    bpy.context.view_layer.update()
    groups = {}
    cutaway_groups = {}
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH" or len(obj.data.materials) > 1:
            continue
        mat = obj.data.materials[0] if obj.data.materials else None
        mat_name = mat.name if mat else "__NONE__"
        vis_shadow = bool(obj.visible_shadow)
        if not _has_protected_ancestor(obj):
            groups.setdefault((mat_name, vis_shadow), []).append(obj)
        else:
            cut_anc = _find_cutaway_ancestor(obj)
            if cut_anc is not None:
                cutaway_groups.setdefault((cut_anc.name, mat_name, vis_shadow), []).append(obj)

    for (mat_name, vis_shadow), objs in groups.items():
        if len(objs) < 2:
            continue
        _join_mesh_group(objs, f"static_{mat_name}", vis_shadow, col=col, parent=None)

    for (cut_name, mat_name, vis_shadow), objs in cutaway_groups.items():
        if len(objs) < 2:
            continue
        cut_parent = bpy.data.objects.get(cut_name)
        _join_mesh_group(objs, f"{cut_name}_{mat_name}", vis_shadow, col=col, parent=cut_parent)

    # Prune empty non-protected group empties left without children
    removed = True
    while removed:
        removed = False
        for obj in list(bpy.context.scene.objects):
            if obj.type == "EMPTY" and not _has_protected_ancestor(obj) and len(obj.children) == 0:
                bpy.data.objects.remove(obj, do_unlink=True)
                removed = True


def export_glb(filename, selected_only=False):
    path = filename if os.path.isabs(filename) else os.path.join(EXPORTS_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        use_selection=selected_only,
        export_apply=False,
        export_cameras=False,
        export_lights=False,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    kb = os.path.getsize(path) / 1024.0
    print(f"Exported GLB -> {path} ({kb:.1f} KB)")
