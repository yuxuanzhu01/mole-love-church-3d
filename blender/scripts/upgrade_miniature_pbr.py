#!/usr/bin/env python3
"""
Blender 4.0+ Technical Artist Script: Next-Gen Realistic Miniature PBR Upgrade
=============================================================================
Automatically upgrades selected mesh objects from flat low-poly cartoon materials
to tactile "Next-Gen Realistic Miniature Diorama" PBR materials using Cycles + AgX.

Node Pipeline (Principled BSDF):
1. Procedural Stone Grain: Noise Texture + Voronoi Texture mixed via Color Mix
   -> warm-tinted Base Color & localized matte/micro-sheen Roughness variation.
2. Edge Wear & Crevice Aging: Ambient Occlusion + ColorRamp -> subtle worn-edge
   highlights + darkened dusty mortar/crevice sediment.
3. Miniature Bevel & Micro-Bump: ShaderNodeBevel (radius=0.005) chained into
   ShaderNodeBump.Normal (driven by procedural micro-grain) -> BSDF Normal.
4. Render & Color Management: Switches engine to Cycles and View Transform to AgX.

Usage inside Blender:
  1. Select one or more mesh objects in the 3D Viewport.
  2. Open this script in the Scripting tab and click "Run Script" (Alt+P).
"""

import bpy


def configure_cycles_agx(scene=None, samples=128):
    """Switch scene render engine to Cycles and Color Management to AgX."""
    scene = scene or bpy.context.scene
    scene.render.engine = "CYCLES"

    # Prefer GPU if available, otherwise keep CPU safely
    scene.cycles.use_denoising = True
    scene.cycles.samples = samples

    vs = scene.view_settings
    # Blender 4.0+ ships with AgX; guard gracefully for older 3.x installs
    try:
        vs.view_transform = "AgX"
        try:
            vs.look = "AgX - Punchy"
        except TypeError:
            vs.look = "None"
    except TypeError:
        vs.view_transform = "Filmic"
        vs.look = "Medium High Contrast"

    vs.exposure = 0.0
    vs.gamma = 1.0


def _get_base_rgb(mat):
    """Extract existing material Base Color (if any) to preserve warm scene palette."""
    if mat and mat.use_nodes and mat.node_tree:
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf and not bsdf.inputs["Base Color"].is_linked:
            c = bsdf.inputs["Base Color"].default_value
            return (c[0], c[1], c[2])
    # Default warm miniature travertine/sandstone palette
    return (0.76, 0.67, 0.54)


def upgrade_material_to_miniature_pbr(
    mat,
    warm_tint=(0.82, 0.72, 0.58),
    grain_scale=18.0,
    voronoi_scale=42.0,
    bevel_radius=0.005,
    bump_strength=0.18,
    bump_distance=0.008,
    ao_distance=0.22,
):
    """Rebuild a material's node tree into a procedural realistic miniature PBR shader."""
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    # Preserve original warm hue blended toward warm stone tint
    orig_rgb = _get_base_rgb(mat)
    base_warm = (
        orig_rgb[0] * 0.65 + warm_tint[0] * 0.35,
        orig_rgb[1] * 0.65 + warm_tint[1] * 0.35,
        orig_rgb[2] * 0.65 + warm_tint[2] * 0.35,
    )
    dark_crevice = (base_warm[0] * 0.34, base_warm[1] * 0.31, base_warm[2] * 0.27, 1.0)
    mid_stone = (base_warm[0] * 0.92, base_warm[1] * 0.90, base_warm[2] * 0.86, 1.0)
    worn_edge = (
        min(1.0, base_warm[0] * 1.18 + 0.05),
        min(1.0, base_warm[1] * 1.15 + 0.04),
        min(1.0, base_warm[2] * 1.10 + 0.03),
        1.0,
    )

    nodes.clear()

    # Output & Principled BSDF
    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (780, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (440, 0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.42
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # --- 1. Procedural Stone Grain (Object-space Noise + Voronoi) ---
    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-1080, 0)

    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-880, 0)
    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-640, 220)
    noise.inputs["Scale"].default_value = grain_scale
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.62
    noise.inputs["Distortion"].default_value = 0.15
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.location = (-640, -60)
    voronoi.feature = "F1"
    voronoi.inputs["Scale"].default_value = voronoi_scale
    voronoi.inputs["Randomness"].default_value = 0.85
    links.new(mapping.outputs["Vector"], voronoi.inputs["Vector"])

    # Mix Noise & Voronoi for fine mineral stone grain
    mix_grain = nodes.new("ShaderNodeMix")
    mix_grain.data_type = "FLOAT"
    mix_grain.location = (-380, 120)
    mix_grain.inputs["Factor"].default_value = 0.35
    links.new(noise.outputs["Fac"], mix_grain.inputs["A"])
    links.new(voronoi.outputs["Distance"], mix_grain.inputs["B"])

    # Map stone grain into subtle warm mineral tonal variation
    grain_ramp = nodes.new("ShaderNodeValToRGB")
    grain_ramp.location = (-140, 320)
    grain_ramp.color_ramp.elements[0].position = 0.25
    grain_ramp.color_ramp.elements[0].color = (
        base_warm[0] * 0.78,
        base_warm[1] * 0.75,
        base_warm[2] * 0.70,
        1.0,
    )
    grain_ramp.color_ramp.elements[1].position = 0.78
    grain_ramp.color_ramp.elements[1].color = (
        min(1.0, base_warm[0] * 1.08),
        min(1.0, base_warm[1] * 1.05),
        min(1.0, base_warm[2] * 1.01),
        1.0,
    )
    links.new(mix_grain.outputs["Result"], grain_ramp.inputs["Fac"])

    # Roughness variation (localized subtle micro-sheen vs matte stone: 0.48 ~ 0.86)
    rough_ramp = nodes.new("ShaderNodeValToRGB")
    rough_ramp.location = (-140, 40)
    rough_ramp.color_ramp.elements[0].position = 0.22
    rough_ramp.color_ramp.elements[0].color = (0.48, 0.48, 0.48, 1.0)
    rough_ramp.color_ramp.elements[1].position = 0.80
    rough_ramp.color_ramp.elements[1].color = (0.86, 0.86, 0.86, 1.0)
    links.new(mix_grain.outputs["Result"], rough_ramp.inputs["Fac"])

    # --- 2. Edge Wear & Grout/Crevice Aging (Ambient Occlusion + ColorRamp) ---
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.only_local = False
    ao.location = (-640, 520)
    ao.inputs["Distance"].default_value = ao_distance

    ao_ramp = nodes.new("ShaderNodeValToRGB")
    ao_ramp.location = (-360, 520)
    cr = ao_ramp.color_ramp
    cr.elements[0].position = 0.22  # Deep mortar / crevice dust sediment
    cr.elements[0].color = dark_crevice
    e_mid = cr.elements.new(0.62)   # Clean mid-surface stone
    e_mid.color = mid_stone
    cr.elements[2].position = 0.92  # Exposed tile edge subtle wear highlight
    cr.elements[2].color = worn_edge
    links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])

    # Combine procedural grain + AO crevice/edge wear into Base Color
    mix_col = nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.location = (160, 280)
    mix_col.inputs["Factor"].default_value = 0.82
    links.new(grain_ramp.outputs["Color"], mix_col.inputs["A"])
    links.new(ao_ramp.outputs["Color"], mix_col.inputs["B"])
    links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # Also let dusty crevices be slightly rougher (more matte) than worn edges
    ao_rough_mix = nodes.new("ShaderNodeMix")
    ao_rough_mix.data_type = "FLOAT"
    ao_rough_mix.location = (160, 40)
    ao_rough_mix.inputs["Factor"].default_value = 0.30
    links.new(rough_ramp.outputs["Color"], ao_rough_mix.inputs["A"])
    links.new(ao.outputs["AO"], ao_rough_mix.inputs["B"])
    links.new(ao_rough_mix.outputs["Result"], bsdf.inputs["Roughness"])

    # --- 3. Miniature Bevel (0.005m) + Micro-Grain Bump Normal ---
    bevel = nodes.new("ShaderNodeBevel")
    bevel.samples = 8
    bevel.location = (-140, -320)
    bevel.inputs["Radius"].default_value = bevel_radius

    bump = nodes.new("ShaderNodeBump")
    bump.location = (160, -240)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = bump_distance
    links.new(mix_grain.outputs["Result"], bump.inputs["Height"])
    links.new(bevel.outputs["Normal"], bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def upgrade_selected_objects():
    """Upgrade all materials on currently selected mesh objects and optimize render settings."""
    configure_cycles_agx()

    selected = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    if not selected:
        print("[MiniaturePBR] No mesh objects selected. Select meshes first and re-run.")
        return

    upgraded = set()
    for obj in selected:
        if not obj.data.materials:
            mat = bpy.data.materials.new(name=f"{obj.name}_MiniaturePBR")
            obj.data.materials.append(mat)
        for mat in obj.data.materials:
            if mat is None or mat.name in upgraded:
                continue
            upgrade_material_to_miniature_pbr(mat)
            upgraded.add(mat.name)
            print(f"[MiniaturePBR] Upgraded material: {mat.name}")

    print(
        f"[MiniaturePBR] Done! Upgraded {len(upgraded)} material(s) on {len(selected)} object(s). "
        f"Engine={bpy.context.scene.render.engine}, ViewTransform={bpy.context.scene.view_settings.view_transform}"
    )


if __name__ == "__main__":
    upgrade_selected_objects()
