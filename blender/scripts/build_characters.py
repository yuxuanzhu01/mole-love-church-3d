#!/usr/bin/env python3
"""Build 1:1 faithful stylized 3D Mole's World characters (v4 Polish & 7-Outfit Wardrobe Edition)
in Blender 4.0.2:
  - player_mole  (classic light sky-blue spherical-head Mole, ZERO cheek blushes + 7 tailored
                  everyday outfits: outfit_overalls / outfit_student / outfit_molele /
                  outfit_summer / outfit_raincoat / outfit_hoodie / outfit_sailor)
  - lamu_pet     (detached top-level vivid-red apple-sphere Lamu with iconic rosy cheeks &
                  named lamu_leaf_L / lamu_leaf_R leaf pivots, bottom at local y=0)
  - npc_claw     (克劳神父 + golden 3-leaf Super Lamu claw_lamu)
  - npc_aier     (艾尔警官)
  - npc_amy      (艾米记者 — v4 beautified pastel-pink reporter with sleek swept bangs & beret)
  - npc_tutu     (兔兔主编)
  - npc_jessie   (杰西向导)

Saves:
  blender/scenes/characters.blend
  exports/characters.glb
  renders/mole_v4_turnaround.png
  renders/amy_v4_closeup.png
  renders/characters_v4_showcase.png
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_bpy import (
    t2b, clear_scene, get_or_create_collection, link_obj, set_smooth,
    make_mat, add_empty, add_box, add_cyl, add_sphere, add_torus,
    add_cross_3d, add_star_3d, add_camera, add_sun, add_area_light,
    setup_world_sky, setup_cycles_render, render_to, save_blend, export_glb,
)


# ---------------------------------------------------------------------------
# Color helper (sRGB hex -> linear RGB for Blender Principled BSDF)
# ---------------------------------------------------------------------------
def srgb_hex(hex_str):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0

    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (to_lin(r), to_lin(g), to_lin(b))


def make_char_mats():
    return {
        # Mole fur & skin tones
        "mole_sky_blue": make_mat("MoleSkyBlue", srgb_hex("#66C6FA"), roughness=0.44, specular=0.42),
        "mole_muzzle_cream": make_mat("MoleMuzzleCream", srgb_hex("#F6E2A4"), roughness=0.48, specular=0.35),
        "shoe_blue": make_mat("SneakerBlue", srgb_hex("#3B82C4"), roughness=0.42, specular=0.48),
        "mole_pink": make_mat("MolePink", srgb_hex("#F495BD"), roughness=0.44, specular=0.46),
        "mole_pink_foot": make_mat("MolePinkFoot", srgb_hex("#9E6880"), roughness=0.48),
        "mole_cream": make_mat("MoleBellyCream", srgb_hex("#F9E7A8"), roughness=0.48, specular=0.35),
        "mole_peach": make_mat("MolePeach", srgb_hex("#FDE0C8"), roughness=0.46),
        "mole_white": make_mat("MoleWhiteFur", srgb_hex("#F4F4F8"), roughness=0.46),
        "mole_amber": make_mat("MoleAmber", srgb_hex("#E89B34"), roughness=0.44),
        "mole_magenta": make_mat("MoleMagenta", srgb_hex("#EA589B"), roughness=0.44),
        "mole_gold_fur": make_mat("MoleGoldFur", srgb_hex("#F8BC28"), roughness=0.44),
        "mole_muzzle_peach": make_mat("MoleMuzzlePeach", srgb_hex("#FCE3CA"), roughness=0.48),
        "claw_tip": make_mat("MoleClawTip", srgb_hex("#FFF7EA"), roughness=0.36),
        # Facial features
        "mole_nose": make_mat("MoleNoseRed", srgb_hex("#E01D1D"), roughness=0.11, specular=0.95),
        "eye_dark": make_mat("EyeGlossDark", srgb_hex("#121017"), roughness=0.05, specular=0.96),
        "eye_white": make_mat("EyeWhite", (0.985, 0.985, 0.995), roughness=0.12, specular=0.62),
        "eye_catch": make_mat("EyeCatchlight", (1.0, 1.0, 1.0), roughness=0.04, emission=(1, 1, 1), emission_strength=0.9),
        "cheek_pink": make_mat("CheekBlush", srgb_hex("#FF7CA8"), roughness=0.55),
        "cheek_soft": make_mat("CheekBlushSoft", srgb_hex("#FF99BC"), roughness=0.58),
        "mouth_dark": make_mat("MouthBrown", srgb_hex("#54241C"), roughness=0.42),
        "mouth_pink": make_mat("MouthInnerPink", srgb_hex("#F2627C"), roughness=0.44),
        "brow_dark": make_mat("BrowDark", srgb_hex("#2A1B16"), roughness=0.48),
        # Lamu materials
        "lamu_red": make_mat("LamuRed", srgb_hex("#E8221A"), roughness=0.18, specular=0.86),
        "lamu_gold": make_mat("LamuGold", srgb_hex("#FFBA1C"), roughness=0.20, specular=0.80, emission=srgb_hex("#FFB81C"), emission_strength=0.14),
        "lamu_stem": make_mat("LamuStem", srgb_hex("#4D6E23"), roughness=0.50),
        "lamu_leaf": make_mat("LamuLeafLime", srgb_hex("#8AE03E"), roughness=0.34, specular=0.55),
        "lamu_leaf_gold": make_mat("LamuLeafGold", srgb_hex("#FFE258"), roughness=0.26, specular=0.65, emission=srgb_hex("#FFD43B"), emission_strength=0.18),
        # Everyday Casual Player Outfits
        "denim_blue": make_mat("OverallsDenim", srgb_hex("#2D6FD4"), roughness=0.56, specular=0.32),
        "denim_cuff": make_mat("OverallsCuff", srgb_hex("#4B8AE6"), roughness=0.58, specular=0.28),
        "student_hat_brown": make_mat("StudentHatBrown", srgb_hex("#B86B22"), roughness=0.52),
        "student_band_amber": make_mat("StudentBandAmber", srgb_hex("#F7B924"), roughness=0.44),
        "student_tie_sky": make_mat("StudentTieSky", srgb_hex("#2CA8F5"), roughness=0.44),
        "student_shorts_yellow": make_mat("StudentShortsYellow", srgb_hex("#F8C92A"), roughness=0.50),
        "molele_vest_amber": make_mat("MoleleVestAmber", srgb_hex("#F4A922"), roughness=0.50),
        "molele_scarf_red": make_mat("MoleleScarfRed", srgb_hex("#E62828"), roughness=0.46),
        "molele_belt_leather": make_mat("MoleleBeltLeather", srgb_hex("#6B3A1E"), roughness=0.46),
        "molele_pants_brown": make_mat("MolelePantsBrown", srgb_hex("#8A542A"), roughness=0.54),
        "molele_buckle_gold": make_mat("MoleleBuckleGold", srgb_hex("#F7C228"), roughness=0.22, metallic=0.72),
        "summer_hair_lav": make_mat("SummerHairLav", srgb_hex("#9BA8D9"), roughness=0.44, specular=0.42),
        "summer_hat_cream": make_mat("SummerHatCream", srgb_hex("#FAF0DF"), roughness=0.54),
        "summer_ribbon_sky": make_mat("SummerRibbonSky", srgb_hex("#58B8F6"), roughness=0.44),
        "summer_skirt_sky": make_mat("SummerSkirtSky", srgb_hex("#98D8FA"), roughness=0.50),
        "summer_dot_blue": make_mat("SummerDotBlue", srgb_hex("#4EA4E8"), roughness=0.46),
        # v4 New Outfits: Raincoat, Strawberry Hoodie, Classic Sailor
        "raincoat_yellow": make_mat("RaincoatYellow", srgb_hex("#FFD422"), roughness=0.22, specular=0.72),
        "raincoat_orange": make_mat("RaincoatDuckOrange", srgb_hex("#FF8E24"), roughness=0.26, specular=0.62),
        "raincoat_white": make_mat("RaincoatWhite", srgb_hex("#FFFFFF"), roughness=0.24, specular=0.65),
        "hoodie_cream": make_mat("HoodieCream", srgb_hex("#FAF5EA"), roughness=0.58, specular=0.30),
        "hoodie_coral": make_mat("HoodieCoral", srgb_hex("#FF829E"), roughness=0.52, specular=0.34),
        "strawberry_red": make_mat("StrawberryRed", srgb_hex("#EE2B47"), roughness=0.30, specular=0.62),
        "strawberry_leaf": make_mat("StrawberryLeaf", srgb_hex("#4AC444"), roughness=0.42),
        "strawberry_seed": make_mat("StrawberrySeed", srgb_hex("#FFE57A"), roughness=0.40),
        "sky_denim": make_mat("SkyDenim", srgb_hex("#6EB0EB"), roughness=0.56, specular=0.30),
        "sailor_navy": make_mat("SailorNavy", srgb_hex("#1E4380"), roughness=0.48, specular=0.36),
        "sailor_red": make_mat("SailorBowRed", srgb_hex("#E6242E"), roughness=0.42, specular=0.45),
        # v4 Beautified Amy Reporter Palette
        "amy_fur_pink": make_mat("AmyFurPink", srgb_hex("#F693C0"), roughness=0.44, specular=0.44),
        "amy_hair_plum": make_mat("AmyHairPlum", srgb_hex("#5E3852"), roughness=0.38, specular=0.46),
        "amy_beret_amber": make_mat("AmyBeretAmber", srgb_hex("#F9B222"), roughness=0.40, specular=0.48),
        "amy_beret_band": make_mat("AmyBeretBand", srgb_hex("#C83458"), roughness=0.44),
        "amy_shirt_butter": make_mat("AmyShirtButter", srgb_hex("#FFE04A"), roughness=0.48),
        "amy_vest_slate": make_mat("AmyVestSlate", srgb_hex("#384563"), roughness=0.52),
        "lens_cyan": make_mat("CameraLensCyan", srgb_hex("#24B8F2"), roughness=0.05, metallic=0.22, specular=0.98),
        # NPCs & shared materials
        "white": make_mat("ClothWhite", srgb_hex("#F8F9FC"), roughness=0.54),
        "cream": make_mat("ClothCream", srgb_hex("#FCF5E4"), roughness=0.56),
        "crimson": make_mat("ClothCrimson", srgb_hex("#DA2428"), roughness=0.46),
        "navy": make_mat("PoliceNavy", srgb_hex("#1D3460"), roughness=0.48),
        "black": make_mat("GlossBlack", srgb_hex("#191C24"), roughness=0.20, specular=0.82),
        "gold": make_mat("BrightGold", srgb_hex("#F8C428"), roughness=0.22, metallic=0.72),
        "silver": make_mat("MetalSilver", srgb_hex("#D4DBE4"), roughness=0.20, metallic=0.84),
        "wood": make_mat("StaffWood", srgb_hex("#8E5428"), roughness=0.60),
        "brown": make_mat("BootBrown", srgb_hex("#5D351E"), roughness=0.48),
        "sole_white": make_mat("ShoeSoleWhite", srgb_hex("#F3F1EC"), roughness=0.50),
        "bucket_yellow": make_mat("HatOrangeYellow", srgb_hex("#FAAE18"), roughness=0.46),
        "shirt_yellow": make_mat("ShirtYellow", srgb_hex("#FAD724"), roughness=0.50),
        "vest_charcoal": make_mat("VestCharcoal", srgb_hex("#383E4E"), roughness=0.60),
        "hair_indigo": make_mat("HairIndigo", srgb_hex("#252D4E"), roughness=0.44),
        "hair_orange": make_mat("HairOrange", srgb_hex("#F5881E"), roughness=0.42),
        "ear_pink": make_mat("InnerEarLavender", srgb_hex("#F5ACD4"), roughness=0.54),
        "tutu_teal": make_mat("TutuTeal", srgb_hex("#279B8E"), roughness=0.50),
        "book_emerald": make_mat("BookEmerald", srgb_hex("#288A54"), roughness=0.46),
        "mush_yellow": make_mat("MushYellow", srgb_hex("#FAD826"), roughness=0.40),
        "mush_spot": make_mat("MushSpotSky", srgb_hex("#3AB8F6"), roughness=0.40),
        "qmark_purple": make_mat("QMarkPurple", srgb_hex("#8E32D8"), roughness=0.36),
        "guide_lime": make_mat("GuideLime", srgb_hex("#7ED932"), roughness=0.48),
        "guide_dark": make_mat("GuideDarkGreen", srgb_hex("#2C7B30"), roughness=0.52),
        "mega_cyan": make_mat("MegaCyan", srgb_hex("#2AAAE8"), roughness=0.30, specular=0.68),
        "lens_glass": make_mat("LensGlass", srgb_hex("#1D3856"), roughness=0.06, metallic=0.38, specular=0.95),
        "studio_floor": make_mat("StudioFloor", srgb_hex("#F2EDE4"), roughness=0.80),
        "studio_riser": make_mat("StudioRiser", srgb_hex("#EBE5DA"), roughness=0.78),
    }


# ---------------------------------------------------------------------------
# v3 Analytical Spherical-Head + Compact Chubby Torso Profiles
# ---------------------------------------------------------------------------
HEAD_CY = 1.24
HEAD_RX = 0.525
HEAD_RY = 0.490
HEAD_RZ = 0.505


def head_profile_local(dy):
    """Smooth spherical head radii (rx, rz) at local height dy in [-HEAD_RY, +HEAD_RY].
    Includes a subtle +3.5% plush lower-cheek fullness so the head feels soft & adorable 360°."""
    u = dy / HEAD_RY
    if u <= -1.0 or u >= 1.0:
        return (0.0, 0.0)
    c = math.sqrt(max(0.0, 1.0 - u * u))
    cheek_x = 1.0 + 0.036 * math.exp(-((u + 0.20) / 0.44) ** 2) * c
    cheek_z = 1.0 + 0.020 * math.exp(-((u + 0.20) / 0.44) ** 2) * c
    return (HEAD_RX * c * cheek_x, HEAD_RZ * c * cheek_z)


def head_profile_world(y):
    """Evaluate spherical head radii (rx, rz) in character world height y."""
    return head_profile_local(y - HEAD_CY)


# Compact chubby pear/egg torso extending gently into the bottom of the spherical head
# (y = 0.84..0.95 is an internal rounded neck plug so head_group bob +0.055 or ±8° tilt NEVER shows a gap!)
TORSO_CTRL = [
    (0.16, 0.000, 0.000),
    (0.19, 0.215, 0.195),
    (0.25, 0.345, 0.315),
    (0.35, 0.422, 0.386),
    (0.46, 0.440, 0.402),  # widest plump belly (noticeably narrower than 0.54 spherical head!)
    (0.58, 0.415, 0.380),
    (0.69, 0.362, 0.334),  # rounded shoulders
    (0.78, 0.305, 0.284),  # soft cute neck tuck
    (0.84, 0.278, 0.260),  # snug overlap into bottom of spherical head
    (0.91, 0.235, 0.220),  # hidden safely inside head sphere
    (0.96, 0.000, 0.000),  # closed internal top cap
]


def torso_profile(y):
    """Smoothly evaluate (rx, rz) of the compact chubby Mole torso at world height y."""
    if y <= TORSO_CTRL[0][0] or y >= TORSO_CTRL[-1][0]:
        return (0.0, 0.0)
    for i in range(len(TORSO_CTRL) - 1):
        y0, rx0, rz0 = TORSO_CTRL[i]
        y1, rx1, rz1 = TORSO_CTRL[i + 1]
        if y0 <= y <= y1:
            t = (y - y0) / max(1e-6, (y1 - y0))
            s = t * t * (3.0 - 2.0 * t)
            return (rx0 + (rx1 - rx0) * s, rz0 + (rz1 - rz0) * s)
    return (0.0, 0.0)


def build_head_profile_pts(rings=18):
    """Sample spherical head profile densely near poles for a silky 360° sphere."""
    pts = []
    for i in range(rings + 1):
        theta = -0.5 * math.pi + math.pi * i / rings
        dy = math.sin(theta) * HEAD_RY
        if i == 0:
            pts.append((-HEAD_RY, 0.0, 0.0))
        elif i == rings:
            pts.append((HEAD_RY, 0.0, 0.0))
        else:
            rx, rz = head_profile_local(dy)
            pts.append((dy, rx, rz))
    return pts


def build_torso_profile_pts(rings=14):
    """Sample smooth torso profile from y=0.16 to y=0.96."""
    y_min, y_max = TORSO_CTRL[0][0], TORSO_CTRL[-1][0]
    pts = [(y_min, 0.0, 0.0)]
    for i in range(1, rings):
        u = i / rings
        # Slightly denser sampling at bottom & neck curves
        y = y_min + (y_max - y_min) * u
        rx, rz = torso_profile(y)
        pts.append((y, rx, rz))
    pts.append((y_max, 0.0, 0.0))
    return pts


# ---------------------------------------------------------------------------
# BMesh Organic Sculpting Helpers
# ---------------------------------------------------------------------------
def finish_bmesh(bm, name, mat, col, parent=None, pos=(0, 0, 0), rot_xyz=None,
                 subsurf=0, smooth=True, outward_ref=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if outward_ref is not None and len(bm.faces) > 0:
        ref_v = Vector(t2b(*outward_ref))
        dot_sum = 0.0
        for f in bm.faces:
            dot_sum += f.normal.dot(f.calc_center_median() - ref_v)
        if dot_sum < 0.0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    if rot_xyz is not None:
        obj.rotation_euler = Euler((rot_xyz[0], -rot_xyz[2], rot_xyz[1]), "XYZ")
    if mat is not None:
        obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    link_obj(obj, col)
    if subsurf > 0:
        mod = obj.modifiers.new("Subsurf", "SUBSURF")
        mod.levels = subsurf
        mod.render_levels = subsurf
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier="Subsurf")
    set_smooth(obj, smooth)
    return obj


def add_lathe_mesh(name, profile_pts, mat, col, parent=None, segs=22, pos=(0, 0, 0),
                   rot_xyz=None, subsurf=0, z_shift_fn=None):
    """Build a closed organic lathe mesh from [(y, rx, rz), ...] in Three.js space."""
    bm = bmesh.new()
    rings = []
    bottom_cap = None
    top_cap = None

    for idx, (y, rx, rz) in enumerate(profile_pts):
        zc = z_shift_fn(y) if z_shift_fn else 0.0
        if rx < 1e-4 and rz < 1e-4:
            v = bm.verts.new(t2b(0.0, y, zc))
            if idx == 0:
                bottom_cap = v
            else:
                top_cap = v
            continue
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            x = math.sin(a) * rx
            z = math.cos(a) * rz + zc
            ring.append(bm.verts.new(t2b(x, y, z)))
        rings.append(ring)

    for r_i in range(len(rings) - 1):
        r0 = rings[r_i]
        r1 = rings[r_i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if bottom_cap is not None and rings:
        r0 = rings[0]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((bottom_cap, r0[sn], r0[s]))
    if top_cap is not None and rings:
        rl = rings[-1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rl[s], rl[sn], top_cap))

    return finish_bmesh(bm, name, mat, col, parent=parent, pos=pos, rot_xyz=rot_xyz, subsurf=subsurf)


def add_surface_patch(name, profile_fn, y_center, y_half, ang_half, offset, mat, col, parent,
                      y_clamp=(-0.46, 0.46), pinch_top=0.0, n_rad=3, n_ang=24,
                      edge_off=None, subsurf=1):
    """Sculpt a silky surface-conforming oval patch hugging profile_fn(y) on the front (+Z).
    Uses strictly positive edge_off + Catmull-Clark subsurf so the oval contour is razor-smooth."""
    bm = bmesh.new()
    if edge_off is None:
        edge_off = offset * 0.42
    center_rx, center_rz = profile_fn(y_center)
    v_center = bm.verts.new(t2b(0.0, y_center, center_rz + offset))

    ring_verts = []
    for ir in range(1, n_rad + 1):
        frac = ir / n_rad
        ring = []
        for ia in range(n_ang):
            phi = 2.0 * math.pi * ia / n_ang
            dy = math.sin(phi) * y_half * frac
            w_mod = 1.0 - pinch_top * max(0.0, math.sin(phi))
            ang = math.cos(phi) * ang_half * frac * w_mod
            y = max(y_clamp[0], min(y_clamp[1], y_center + dy))
            rx, rz = profile_fn(y)
            if ir == n_rad:
                off = edge_off
            elif ir == n_rad - 1:
                off = edge_off + (offset - edge_off) * 0.72
            else:
                off = offset
            x = math.sin(ang) * (rx + off)
            z = math.cos(ang) * (rz + off)
            ring.append(bm.verts.new(t2b(x, y, z)))
        ring_verts.append(ring)

    r0 = ring_verts[0]
    for ia in range(n_ang):
        ian = (ia + 1) % n_ang
        bm.faces.new((v_center, r0[ia], r0[ian]))

    for ir in range(n_rad - 1):
        ra = ring_verts[ir]
        rb = ring_verts[ir + 1]
        for ia in range(n_ang):
            ian = (ia + 1) % n_ang
            bm.faces.new((ra[ia], rb[ia], rb[ian], ra[ian]))

    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=subsurf,
                        outward_ref=(0.0, y_center, 0.0))


def add_clothing_shell(name, y_bot, y_top, mat, col, parent,
                       profile_fn=torso_profile,
                       offset_top=0.030, offset_bot=0.042, flare_bot=0.0,
                       segs=22, rings_n=8, open_front_ang=0.0, thickness=0.022,
                       subsurf=0, z_bias=0.0):
    """Build a tailored zero-clipping garment shell hugging profile_fn(y) with solid hem."""
    bm = bmesh.new()
    outer_rings = []
    inner_rings = []

    if open_front_ang > 1e-3:
        a_start = open_front_ang
        a_end = 2.0 * math.pi - open_front_ang
        n_pts = segs + 1
        closed_loop = False
    else:
        a_start = 0.0
        a_end = 2.0 * math.pi
        n_pts = segs
        closed_loop = True

    for ir in range(rings_n + 1):
        t = ir / rings_n
        y = y_bot + (y_top - y_bot) * t
        rx, rz = profile_fn(y)
        off = offset_bot + (offset_top - offset_bot) * t
        flare = flare_bot * ((1.0 - t) ** 1.55)
        ro_x = rx + off + flare
        ro_z = rz + off + flare
        ri_x = max(0.05, ro_x - thickness)
        ri_z = max(0.05, ro_z - thickness)

        o_ring = []
        i_ring = []
        for s in range(n_pts):
            a = a_start + (a_end - a_start) * s / (n_pts if closed_loop else (n_pts - 1))
            sa, ca = math.sin(a), math.cos(a)
            o_ring.append(bm.verts.new(t2b(sa * ro_x, y, ca * ro_z + z_bias)))
            i_ring.append(bm.verts.new(t2b(sa * ri_x, y, ca * ri_z + z_bias)))
        outer_rings.append(o_ring)
        inner_rings.append(i_ring)

    qc = n_pts if closed_loop else n_pts - 1
    for ir in range(rings_n):
        for s in range(qc):
            sn = (s + 1) % n_pts
            bm.faces.new((outer_rings[ir][s], outer_rings[ir][sn], outer_rings[ir + 1][sn], outer_rings[ir + 1][s]))
            bm.faces.new((inner_rings[ir][sn], inner_rings[ir][s], inner_rings[ir + 1][s], inner_rings[ir + 1][sn]))

    for s in range(qc):
        sn = (s + 1) % n_pts
        bm.faces.new((outer_rings[-1][s], outer_rings[-1][sn], inner_rings[-1][sn], inner_rings[-1][s]))
        bm.faces.new((inner_rings[0][s], inner_rings[0][sn], outer_rings[0][sn], outer_rings[0][s]))

    if not closed_loop:
        for ir in range(rings_n):
            bm.faces.new((inner_rings[ir][0], outer_rings[ir][0], outer_rings[ir + 1][0], inner_rings[ir + 1][0]))
            bm.faces.new((outer_rings[ir][-1], inner_rings[ir][-1], inner_rings[ir + 1][-1], outer_rings[ir + 1][-1]))

    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=subsurf)


def add_curved_tube(name, pts_3d, radii, mat, col, parent=None, segs=10, cap=True, subsurf=0):
    """Loft a smooth circular tube along a 3D polyline in Three.js coordinates."""
    bm = bmesh.new()
    rings = []
    n = len(pts_3d)
    prev_u = None
    for i, p in enumerate(pts_3d):
        pv = Vector(t2b(*p))
        if i == 0:
            tang = (Vector(t2b(*pts_3d[1])) - pv).normalized()
        elif i == n - 1:
            tang = (pv - Vector(t2b(*pts_3d[i - 1]))).normalized()
        else:
            tang = (Vector(t2b(*pts_3d[i + 1])) - Vector(t2b(*pts_3d[i - 1]))).normalized()
        if prev_u is None:
            ref = Vector((0, 0, 1)) if abs(tang.z) < 0.88 else Vector((1, 0, 0))
            u = tang.cross(ref).normalized()
        else:
            # Parallel transport to avoid sudden twist along curved paths
            u = (prev_u - tang * prev_u.dot(tang))
            if u.length < 1e-5:
                ref = Vector((0, 0, 1)) if abs(tang.z) < 0.88 else Vector((1, 0, 0))
                u = tang.cross(ref).normalized()
            else:
                u.normalize()
        prev_u = u
        v = tang.cross(u).normalized()
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            pos = pv + (u * math.cos(a) + v * math.sin(a)) * r
            ring.append(bm.verts.new(pos))
        rings.append(ring)

    for i in range(n - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    if cap:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=subsurf)


def add_chunky_shoe(name, pos, shoe_mat, sole_mat, col, parent, rot_y=0.0, scale=(1.0, 1.0, 1.0),
                    sneaker_toecap=False):
    """Oversized adorable Mole chunky rounded shoe with flat sole resting at local y=0.0.
    When sneaker_toecap=True, adds crisp white rubber sneaker toe cap + tiny lace bars."""
    grp = add_empty(f"{name}_grp", pos, col, parent)
    grp.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")

    # Plump rounded shoe upper (rx≈0.17, ry≈0.115, rz≈0.24, flat base at y=0.025)
    bm = bmesh.new()
    segs = 14
    rings_data = [
        (0.020, 0.000, 0.000, 0.04),
        (0.028, 0.162, 0.232, 0.04),
        (0.075, 0.174, 0.246, 0.045),
        (0.135, 0.162, 0.224, 0.035),
        (0.192, 0.122, 0.158, 0.015),
        (0.222, 0.000, 0.000, 0.005),
    ]
    rings = []
    bcap = None
    tcap = None
    for idx, (y, rx, rz, zoff) in enumerate(rings_data):
        rx *= scale[0]
        y *= scale[1]
        rz *= scale[2]
        zoff *= scale[2]
        if rx < 1e-4:
            v = bm.verts.new(t2b(0.0, y, zoff))
            if idx == 0:
                bcap = v
            else:
                tcap = v
            continue
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            x = math.sin(a) * rx
            z = math.cos(a) * rz + zoff
            ring.append(bm.verts.new(t2b(x, y, z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((bcap, rings[0][sn], rings[0][s]))
        bm.faces.new((rings[-1][s], rings[-1][sn], tcap))
    finish_bmesh(bm, name, shoe_mat, col, parent=grp, subsurf=1)

    # Crisp flat white rubber sole resting flush at y=0.00
    sole_prof = [
        (0.000, 0.000, 0.000),
        (0.004, 0.158 * scale[0], 0.226 * scale[2]),
        (0.022, 0.168 * scale[0], 0.238 * scale[2]),
        (0.042, 0.162 * scale[0], 0.230 * scale[2]),
        (0.046, 0.000, 0.000),
    ]
    add_lathe_mesh(f"{name}_sole", sole_prof, sole_mat, col, parent=grp, segs=16,
                   pos=(0.0, 0.0, 0.04 * scale[2]), subsurf=0)

    if sneaker_toecap:
        # Crisp white rubber sneaker toe cap hugging the front rounded tip
        add_sphere(
            f"{name}_toecap",
            (0.0, 0.072 * scale[1], 0.200 * scale[2]),
            0.120, sole_mat, segs=12, rings=8,
            scale=(1.10 * scale[0], 0.56 * scale[1], 0.80 * scale[2]),
            col=col, parent=grp,
        )
        # Cute pair of white sneaker lace bars across the instep
        add_box(f"{name}_lace1", (0.0, 0.168 * scale[1], 0.145 * scale[2]),
                (0.110 * scale[0], 0.018 * scale[1], 0.026 * scale[2]),
                sole_mat, col, grp, rot_xyz=(0.38, 0.0, 0.0), bevel=0.005)
        add_box(f"{name}_lace2", (0.0, 0.145 * scale[1], 0.188 * scale[2]),
                (0.100 * scale[0], 0.018 * scale[1], 0.026 * scale[2]),
                sole_mat, col, grp, rot_xyz=(0.48, 0.0, 0.0), bevel=0.005)
    return grp


def add_mole_arm(prefix, side, pivot_pos, body_mat, claw_mat, col, parent,
                 arm_pose=(0.0, 0.0, 0.0)):
    """Plump tapered Mole arm angled outward (~32°) ending in cute 3-claw white-tipped paw."""
    sgn = -1.0 if side == "L" else 1.0
    arm_piv = add_empty(f"{prefix}limb_arm_{side}", pivot_pos, col, parent)
    if arm_pose != (0.0, 0.0, 0.0):
        arm_piv.rotation_euler = Euler((arm_pose[0], -arm_pose[2], arm_pose[1]), "XYZ")

    arm_prof = [
        (-0.30, 0.000, 0.000),
        (-0.28, 0.068, 0.062),
        (-0.20, 0.092, 0.084),
        (-0.08, 0.104, 0.095),
        (0.02, 0.102, 0.092),
        (0.08, 0.000, 0.000),
    ]
    add_lathe_mesh(f"{prefix}arm_mesh_{side}", arm_prof, body_mat, col, parent=arm_piv,
                   segs=12, pos=(sgn * 0.03, -0.02, 0.02), rot_xyz=(0.08, 0.0, sgn * 0.54), subsurf=1)

    # 3 cute white digging-claw tips at the rounded hand end
    for ci, dz in enumerate((-0.028, 0.0, 0.028)):
        add_sphere(
            f"{prefix}claw_{side}_{ci}",
            (sgn * 0.195, -0.270, 0.044 + dz),
            0.021, claw_mat, segs=8, rings=6, scale=(0.82, 1.45, 0.78), col=col, parent=arm_piv,
            rot_xyz=(0.0, 0.0, sgn * 0.45),
        )
    return arm_piv


def add_sculpted_letter_M(name, pos, scale, mat, col, parent, rot_xyz=(0, 0, 0)):
    """Crisp 3D sculpted 'M' emblem (used on Claw's mitre & Star Cape medallion)."""
    grp = add_empty(name, pos, col, parent)
    if rot_xyz != (0, 0, 0):
        grp.rotation_euler = Euler((rot_xyz[0], -rot_xyz[2], rot_xyz[1]), "XYZ")
    t = 0.20 * scale
    d = 0.16 * scale
    h = 0.95 * scale
    w = 0.42 * scale
    add_box(f"{name}_l", (-w, 0.0, 0.0), (t, h, d), mat, col, grp, bevel=0.015 * scale)
    add_box(f"{name}_r", (w, 0.0, 0.0), (t, h, d), mat, col, grp, bevel=0.015 * scale)
    add_box(f"{name}_dl", (-w * 0.50, 0.08 * scale, 0.0), (t * 0.92, h * 0.76, d), mat, col, grp, rot_xyz=(0, 0, 0.56), bevel=0.012 * scale)
    add_box(f"{name}_dr", (w * 0.50, 0.08 * scale, 0.0), (t * 0.92, h * 0.76, d), mat, col, grp, rot_xyz=(0, 0, -0.56), bevel=0.012 * scale)
    return grp


def add_sculpted_qmark(name, pos, scale, mat, col, parent, rot_xyz=(0, 0, 0)):
    """Bold 3D sculpted '?' mark for Jessie's iconic mushroom hat."""
    grp = add_empty(name, pos, col, parent)
    if rot_xyz != (0, 0, 0):
        grp.rotation_euler = Euler((rot_xyz[0], -rot_xyz[2], rot_xyz[1]), "XYZ")
    pts = [
        (-0.26 * scale, 0.34 * scale, 0.0),
        (-0.18 * scale, 0.52 * scale, 0.0),
        (0.05 * scale, 0.56 * scale, 0.0),
        (0.24 * scale, 0.44 * scale, 0.0),
        (0.22 * scale, 0.22 * scale, 0.0),
        (0.02 * scale, 0.08 * scale, 0.0),
        (0.00 * scale, -0.10 * scale, 0.0),
    ]
    add_curved_tube(f"{name}_hook", pts, 0.115 * scale, mat, col, grp, segs=10, cap=True, subsurf=1)
    add_sphere(f"{name}_dot", (0.0, -0.32 * scale, 0.0), 0.118 * scale, mat, segs=10, rings=8, col=col, parent=grp)
    return grp


# ---------------------------------------------------------------------------
# Base v3 Spherical-Head Mole Builder
# ---------------------------------------------------------------------------
def add_mole_base(root, prefix, body_mat, m, col,
                  muzzle_mat=None, belly_mat=None, foot_mat=None,
                  show_belly=True, expression="happy",
                  arm_pose_l=(0, 0, 0), arm_pose_r=(0, 0, 0),
                  cheek_blush=False, sneaker_toecap=False, eye_scale=1.0):
    """Build 1:1 faithful spherical-head Q-version Mole with named Three.js pivots.
    v4: cheek_blush defaults to False so every Mole has a pure, clean spherical face!"""
    mm = muzzle_mat or m["mole_cream"]
    bm_mat = belly_mat or m["mole_cream"]
    fm = foot_mat or m["mole_pink_foot"]

    # 1. Compact chubby torso (y=0.16..0.96, widest rx=0.44 at y=0.46, soft neck tuck y=0.80)
    add_lathe_mesh(f"{prefix}body_torso", build_torso_profile_pts(14), body_mat, col,
                   parent=root, segs=22, subsurf=0)

    # 2. Surface-conforming cream belly patch on front of torso
    #    (named with 'blush' token so Three.js toon outline never adds an edge ridge)
    if show_belly:
        add_surface_patch(
            f"{prefix}belly_blush_patch", torso_profile,
            y_center=0.47, y_half=0.21, ang_half=0.65,
            offset=0.017, mat=bm_mat, col=col, parent=root,
            y_clamp=(0.22, 0.74), n_rad=4, n_ang=22, edge_off=0.009, subsurf=1,
        )

    # 3. Stubby little legs + oversized chunky rounded shoes (flat sole at world y=0.0!)
    for sx, side, toe_rot in ((-0.20, "L", -0.24), (0.20, "R", 0.24)):
        leg_piv = add_empty(f"{prefix}limb_leg_{side}", (sx, 0.24, 0.0), col, root)
        # Stubby connector leg so kicking legs during walk NEVER show a hip gap
        add_cyl(f"{prefix}leg_stub_{side}", (0.0, -0.05, 0.0), 0.115, 0.16, body_mat,
                verts=12, radius_top=0.125, col=col, parent=leg_piv)
        add_chunky_shoe(f"{prefix}foot_{side}", (0.0, -0.24, 0.03), fm, m["sole_white"],
                        col, leg_piv, rot_y=toe_rot, sneaker_toecap=sneaker_toecap)

    # 4. Plump tapered arms + 3 mole digging-claw tips (shoulder pivot at y=0.64)
    arm_l = add_mole_arm(prefix, "L", (-0.38, 0.64, 0.02), body_mat, m["claw_tip"], col, root, arm_pose_l)
    arm_r = add_mole_arm(prefix, "R", (0.38, 0.64, 0.02), body_mat, m["claw_tip"], col, root, arm_pose_r)

    # 5. BIG SPHERICAL HEAD under head_group pivot at exact y=1.24 (matches world.js!)
    head = add_empty(f"{prefix}head_group", (0.0, HEAD_CY, 0.0), col, root)
    add_lathe_mesh(f"{prefix}head_sphere", build_head_profile_pts(18), body_mat, col,
                   parent=head, segs=24, subsurf=0)

    # 6. Flush curved cream/peach muzzle mask wrapping the lower-front spherical face
    #    (named with 'cheek' token so Three.js skips extra toon-outline ridge on the face seam)
    if mm != body_mat:
        add_surface_patch(
            f"{prefix}muzzle_cheek_mask", head_profile_local,
            y_center=-0.20, y_half=0.185, ang_half=0.78,
            offset=0.011, mat=mm, col=col, parent=head,
            y_clamp=(-0.44, 0.04), pinch_top=0.14, n_rad=3, n_ang=24, edge_off=0.005, subsurf=1,
        )

    # 7. Oversized glossy crimson-red round nose seated boldly at upper-center of muzzle (world y≈1.18)
    add_sphere(f"{prefix}nose", (0.0, -0.055, 0.520), 0.155, m["mole_nose"],
               segs=20, rings=14, scale=(1.08, 0.94, 0.98), col=col, parent=head)
    # Flush glossy specular highlight hugged directly onto the red nose curvature (zero side-profile float!)
    add_sphere(f"{prefix}nose_highlight", (-0.056, 0.006, 0.638), 0.028, m["eye_catch"],
               segs=10, rings=8, scale=(1.15, 0.82, 0.28), col=col, parent=head,
               rot_xyz=(-0.38, -0.34, 0.0))

    # 8. Close-set vertical glossy black eyes right above the red nose + double catchlights!
    eye_x = 0.112 + (eye_scale - 1.0) * 0.04
    for sx, side, sgn in ((-eye_x, "L", -1.0), (eye_x, "R", 1.0)):
        # Hug spherical head contour at dy=+0.115 (world y=1.355)
        add_sphere(f"{prefix}eye_{side}", (sx, 0.115, 0.478), 0.062 * eye_scale, m["eye_dark"],
                   segs=14, rings=10, scale=(0.76, 1.38, 0.48), col=col, parent=head,
                   rot_xyz=(-0.22, sgn * 0.20, 0.0))
        # Crisp primary specular catchlight in upper-right
        add_sphere(f"{prefix}eyeh_{side}", (sx + 0.015 * eye_scale, 0.148 + (eye_scale - 1.0) * 0.018, 0.506 + (eye_scale - 1.0) * 0.012),
                   0.019 * eye_scale, m["eye_catch"],
                   segs=8, rings=6, scale=(0.88, 1.15, 0.42), col=col, parent=head)
        # Subtle lower-left sparkle catchlight
        add_sphere(f"{prefix}eyeh2_{side}", (sx - 0.014 * eye_scale, 0.090 - (eye_scale - 1.0) * 0.010, 0.504 + (eye_scale - 1.0) * 0.010),
                   0.009 * eye_scale, m["eye_catch"],
                   segs=8, rings=6, col=col, parent=head)

    # 9. Cheek blush disabled by default on all Moles in v4 (kept optional for API parity)
    if cheek_blush:
        blush_mat = m["cheek_pink"] if expression in ("lashes", "open_smile_lashes") else m["cheek_soft"]
        rx_c, rz_c = head_profile_local(-0.075)
        for ang_c, side, sgn in ((-0.54, "L", -1.0), (0.54, "R", 1.0)):
            cx = math.sin(ang_c) * (rx_c + 0.003)
            cz = math.cos(ang_c) * (rz_c + 0.003)
            add_sphere(f"{prefix}cheek_{side}", (cx, -0.075, cz), 0.056, blush_mat,
                       segs=10, rings=8, scale=(1.18, 0.62, 0.15), col=col, parent=head,
                       rot_xyz=(0.14, ang_c, 0.0))

    # 10. Expressive smiles, eyebrows & eyelashes
    if expression == "determined":
        # Ai'er's cute furrowed V-eyebrows hugging forehead + resolute small mouth
        for sx, sgn in ((-0.118, -1.0), (0.118, 1.0)):
            add_box(f"{prefix}brow_{sgn}", (sx, 0.235, 0.448), (0.125, 0.028, 0.026),
                    m["brow_dark"], col, head, rot_xyz=(-0.38, sgn * 0.22, sgn * 0.30), bevel=0.009)
        smile_pts = [(-0.082, -0.245, 0.448), (0.0, -0.232, 0.460), (0.082, -0.245, 0.448)]
        add_curved_tube(f"{prefix}mouth", smile_pts, 0.012, m["mouth_dark"], col, head, segs=8)
    elif expression in ("open_smile", "open_smile_lashes"):
        add_sphere(f"{prefix}mouth_open", (0.0, -0.248, 0.446), 0.068, m["mouth_pink"],
                   segs=12, rings=8, scale=(1.15, 0.92, 0.36), col=col, parent=head,
                   rot_xyz=(0.42, 0.0, 0.0))
        smile_pts = [(-0.095, -0.215, 0.456), (0.0, -0.232, 0.470), (0.095, -0.215, 0.456)]
        add_curved_tube(f"{prefix}mouth_rim", smile_pts, 0.011, m["mouth_dark"], col, head, segs=8)
    else:
        smile_pts = [
            (-0.095, -0.218, 0.456),
            (-0.042, -0.252, 0.462),
            (0.042, -0.252, 0.462),
            (0.095, -0.218, 0.456),
        ]
        add_curved_tube(f"{prefix}mouth", smile_pts, 0.012, m["mouth_dark"], col, head, segs=8)

    if expression in ("lashes", "open_smile_lashes"):
        lx_off = 0.155 + (eye_scale - 1.0) * 0.06
        for sx, side, sgn in ((-lx_off, "L", -1.0), (lx_off, "R", 1.0)):
            add_box(f"{prefix}eyelash_{side}", (sx, 0.165 + (eye_scale - 1.0) * 0.02, 0.464), (0.052, 0.014, 0.014),
                    m["eye_dark"], col, head, rot_xyz=(-0.18, sgn * 0.30, sgn * 0.42), bevel=0.004)
            add_box(f"{prefix}eyelash2_{side}", (sx + sgn * 0.010, 0.132 + (eye_scale - 1.0) * 0.01, 0.466), (0.038, 0.012, 0.012),
                    m["eye_dark"], col, head, rot_xyz=(-0.14, sgn * 0.32, sgn * 0.20), bevel=0.003)

    return head, arm_l, arm_r


# ---------------------------------------------------------------------------
# 1:1 Faithful Detached Lamu Companion (拉仔 / 超级拉姆)
# ---------------------------------------------------------------------------
def add_lamu_leaf_mesh(name, mat, col, parent, scale=1.0, mirror_x=False, extra_rot=(0.0, 0.0, 0.0)):
    """Plump sculpted teardrop-paddle lime-green leaf with subtle V-fold & organic thickness,
    rooted cleanly at (0, 0, 0) in parent pivot space for spring animation."""
    bm = bmesh.new()
    sgn = -1.0 if mirror_x else 1.0
    # (lx_out, ly_up, half_width_z, half_thick_y, v_fold_y)
    sections = [
        (0.00, 0.00, 0.022, 0.016, 0.000),
        (0.06, 0.075, 0.068, 0.028, 0.010),
        (0.14, 0.135, 0.118, 0.036, 0.018),
        (0.22, 0.148, 0.132, 0.038, 0.018),
        (0.29, 0.112, 0.098, 0.030, 0.012),
        (0.35, 0.068, 0.000, 0.000, 0.000),
    ]
    segs = 10
    rings = []
    tip_v = None
    base_v = bm.verts.new(t2b(-0.012 * sgn * scale, -0.008 * scale, 0.0))
    for lx, ly, lw, lt, vfold in sections:
        if lw < 1e-4:
            tip_v = bm.verts.new(t2b(lx * sgn * scale, ly * scale, 0.0))
            continue
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            cz = math.cos(a)
            sy = math.sin(a)
            px = lx * sgn * scale
            # Gentle V-fold upward toward leaf edges gives lush botanical feel!
            py = (ly + sy * lt + abs(cz) * vfold) * scale
            pz = cz * lw * scale
            ring.append(bm.verts.new(t2b(px, py, pz)))
        rings.append(ring)

    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((base_v, rings[0][sn], rings[0][s]))
    for i in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((rings[-1][s], rings[-1][sn], tip_v))

    return finish_bmesh(bm, name, mat, col, parent=parent, pos=(0, 0, 0),
                        rot_xyz=extra_rot, subsurf=1)


def add_lamu_pet(name, pos, m, col, parent=None, scale=1.0, super_lamu=False,
                 leaf_pivot_prefix="lamu_"):
    """Build 1:1 faithful plump apple-sphere 拉仔 (bottom resting at local y=0.0!)
    with named child leaf pivots `<leaf_pivot_prefix>leaf_L` and `<leaf_pivot_prefix>leaf_R`."""
    lp = add_empty(name, pos, col, parent)
    body_mat = m["lamu_gold"] if super_lamu else m["lamu_red"]
    leaf_mat = m["lamu_leaf_gold"] if super_lamu else m["lamu_leaf"]

    # Super plump glossy crimson apple-sphere (rx≈0.34, ry≈0.30, rz≈0.33, center local y=0.29,
    # softly flattened bottom resting cleanly on local y=0.0!)
    lamu_prof = [
        (0.000 * scale, 0.000, 0.000),
        (0.008 * scale, 0.175 * scale, 0.168 * scale),
        (0.045 * scale, 0.275 * scale, 0.265 * scale),
        (0.130 * scale, 0.328 * scale, 0.318 * scale),
        (0.255 * scale, 0.342 * scale, 0.332 * scale),
        (0.385 * scale, 0.318 * scale, 0.308 * scale),
        (0.490 * scale, 0.242 * scale, 0.235 * scale),
        (0.560 * scale, 0.125 * scale, 0.120 * scale),
        (0.585 * scale, 0.000, 0.000),
    ]
    add_lathe_mesh(f"{name}_body", lamu_prof, body_mat, col, parent=lp, segs=20, subsurf=1)

    # Iconic huge glossy white binocular eyes + dark pupils + double catchlights + rosy cheeks!
    for sx, sgn in ((-0.088, -1.0), (0.088, 1.0)):
        add_sphere(f"{name}_eyerim_{sgn}", (sx * scale, 0.295 * scale, 0.295 * scale), 0.112 * scale,
                   m["eye_dark"], segs=14, rings=10, scale=(0.92, 1.24, 0.36), col=col, parent=lp,
                   rot_xyz=(0.0, sgn * 0.16, 0.0))
        add_sphere(f"{name}_eyew_{sgn}", (sx * scale, 0.295 * scale, 0.308 * scale), 0.102 * scale,
                   m["eye_white"], segs=14, rings=10, scale=(0.90, 1.22, 0.38), col=col, parent=lp,
                   rot_xyz=(0.0, sgn * 0.16, 0.0))
        add_sphere(f"{name}_pupil_{sgn}", ((sx - sgn * 0.016) * scale, 0.292 * scale, 0.336 * scale), 0.047 * scale,
                   m["eye_dark"], segs=10, rings=8, scale=(0.78, 1.22, 0.42), col=col, parent=lp)
        add_sphere(f"{name}_catch_{sgn}", ((sx - sgn * 0.012 + 0.012) * scale, 0.324 * scale, 0.354 * scale), 0.019 * scale,
                   m["eye_catch"], segs=8, rings=6, col=col, parent=lp)
        add_sphere(f"{name}_catch2_{sgn}", ((sx - sgn * 0.024 - 0.010) * scale, 0.270 * scale, 0.352 * scale), 0.009 * scale,
                   m["eye_catch"], segs=8, rings=6, col=col, parent=lp)
        add_sphere(f"{name}_cheek_{sgn}", ((sx + sgn * 0.095) * scale, 0.195 * scale, 0.285 * scale), 0.046 * scale,
                   m["cheek_pink"], segs=10, rings=8, scale=(1.28, 0.72, 0.32), col=col, parent=lp,
                   rot_xyz=(0.12, sgn * 0.45, 0.0))

    # Tiny happy V-smile centered right below eyes
    smile_pts = [
        (-0.046 * scale, 0.168 * scale, 0.312 * scale),
        (0.0, 0.142 * scale, 0.318 * scale),
        (0.046 * scale, 0.168 * scale, 0.312 * scale),
    ]
    add_curved_tube(f"{name}_mouth_smile", smile_pts, 0.010 * scale, m["mouth_dark"], col, lp, segs=6)

    # Top wooden stem rising from crown (local y ≈ 0.56..0.67)
    stem_pts = [
        (0.0, 0.55 * scale, 0.0),
        (0.0, 0.61 * scale, 0.0),
        (0.0, 0.67 * scale, 0.0),
    ]
    add_curved_tube(f"{name}_stem", stem_pts, [0.030 * scale, 0.025 * scale, 0.021 * scale],
                    m["lamu_stem"], col, lp, segs=8, cap=True)

    # Explicitly named child leaf pivot empties for world.js spring bounce!
    leaf_piv_l = add_empty(f"{leaf_pivot_prefix}leaf_L", (0.0, 0.665 * scale, 0.0), col, lp)
    add_lamu_leaf_mesh(f"{name}_leaf_mesh_L", leaf_mat, col, leaf_piv_l, scale=scale,
                       mirror_x=True, extra_rot=(0.0, 0.12, -0.14))

    leaf_piv_r = add_empty(f"{leaf_pivot_prefix}leaf_R", (0.0, 0.665 * scale, 0.0), col, lp)
    add_lamu_leaf_mesh(f"{name}_leaf_mesh_R", leaf_mat, col, leaf_piv_r, scale=scale,
                       mirror_x=False, extra_rot=(0.0, -0.12, 0.14))

    if super_lamu:
        # 3rd royal center-back golden leaf for Father Claw's Super Lamu!
        leaf_piv_c = add_empty(f"{leaf_pivot_prefix}leaf_C", (0.0, 0.675 * scale, -0.02 * scale), col, lp)
        add_lamu_leaf_mesh(f"{name}_leaf_mesh_C", leaf_mat, col, leaf_piv_c, scale=scale * 0.92,
                           mirror_x=False, extra_rot=(0.0, math.pi * 0.5, 0.42))
    return lp


# ---------------------------------------------------------------------------
# Tailored Everyday Casual Garment Helpers (Zero-Clipping on v3 Spherical-Head Mole!)
# ---------------------------------------------------------------------------
def add_conformal_panel(name, profile_fn, y_bot, y_top, ang_center, half_ang_bot, half_ang_top,
                        offset, thickness, mat, col, parent, n_y=6, n_a=10,
                        offset_top=None, subsurf=0):
    """Build a solid curved 3D cloth panel conforming smoothly to profile_fn(y)."""
    bm = bmesh.new()
    off_t = offset if offset_top is None else offset_top
    o_rings, i_rings = [], []
    for iy in range(n_y + 1):
        t = iy / n_y
        y = y_bot + (y_top - y_bot) * t
        rx, rz = profile_fn(y)
        off = offset + (off_t - offset) * t
        ha = half_ang_bot + (half_ang_top - half_ang_bot) * t
        ro_x, ro_z = rx + off, rz + off
        ri_x, ri_z = max(0.05, ro_x - thickness), max(0.05, ro_z - thickness)
        orng, irng = [], []
        for ia in range(n_a + 1):
            a = ang_center - ha + 2.0 * ha * ia / n_a
            sa, ca = math.sin(a), math.cos(a)
            orng.append(bm.verts.new(t2b(sa * ro_x, y, ca * ro_z)))
            irng.append(bm.verts.new(t2b(sa * ri_x, y, ca * ri_z)))
        o_rings.append(orng)
        i_rings.append(irng)

    for iy in range(n_y):
        for ia in range(n_a):
            bm.faces.new((o_rings[iy][ia], o_rings[iy][ia + 1], o_rings[iy + 1][ia + 1], o_rings[iy + 1][ia]))
            bm.faces.new((i_rings[iy][ia + 1], i_rings[iy][ia], i_rings[iy + 1][ia], i_rings[iy + 1][ia + 1]))
    for ia in range(n_a):
        bm.faces.new((o_rings[-1][ia], o_rings[-1][ia + 1], i_rings[-1][ia + 1], i_rings[-1][ia]))
        bm.faces.new((i_rings[0][ia], i_rings[0][ia + 1], o_rings[0][ia + 1], o_rings[0][ia]))
    for iy in range(n_y):
        bm.faces.new((i_rings[iy][0], o_rings[iy][0], o_rings[iy + 1][0], i_rings[iy + 1][0]))
        bm.faces.new((o_rings[iy][-1], i_rings[iy][-1], i_rings[iy + 1][-1], o_rings[iy + 1][-1]))

    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=subsurf)


def add_flat_strap(name, pts_3d, half_w, half_t, mat, col, parent, center_ref=(0.0, 0.56, 0.0)):
    """Loft a neat flattened woven cloth strap along a 3D polyline hugging the torso."""
    bm = bmesh.new()
    ref_v = Vector(t2b(*center_ref))
    rings = []
    n = len(pts_3d)
    # 8-vertex rounded-rectangle cross-section
    cs = [
        (1.0, 0.6), (0.6, 1.0), (-0.6, 1.0), (-1.0, 0.6),
        (-1.0, -0.6), (-0.6, -1.0), (0.6, -1.0), (1.0, -0.6),
    ]
    for i, p in enumerate(pts_3d):
        pv = Vector(t2b(*p))
        if i == 0:
            tang = (Vector(t2b(*pts_3d[1])) - pv).normalized()
        elif i == n - 1:
            tang = (pv - Vector(t2b(*pts_3d[i - 1]))).normalized()
        else:
            tang = (Vector(t2b(*pts_3d[i + 1])) - Vector(t2b(*pts_3d[i - 1]))).normalized()
        rad = (pv - ref_v)
        rad = (rad - tang * rad.dot(tang))
        if rad.length < 1e-4:
            rad = Vector((0, 0, 1))
        else:
            rad.normalize()
        lat = tang.cross(rad).normalized()
        ring = []
        for cw, ct in cs:
            vpos = pv + lat * (cw * half_w) + rad * (ct * half_t)
            ring.append(bm.verts.new(vpos))
        rings.append(ring)

    m_cs = len(cs)
    for i in range(n - 1):
        for s in range(m_cs):
            sn = (s + 1) % m_cs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=0)


def add_hair_strand(name, pts_3d, half_ws, half_ts, mat, col, parent,
                    center_ref=(0.0, 0.0, 0.0), tip_start=True, tip_end=True, subsurf=1):
    """Sculpt a sleek Pixar-style tapered almond-profile hair lock hugging a spherical head."""
    bm = bmesh.new()
    ref_v = Vector(t2b(*center_ref))
    n = len(pts_3d)
    # 8-point smooth almond / plump ribbon cross-section (lat_w, rad_t)
    cs = [
        (1.00, 0.00), (0.68, 0.72), (0.00, 1.00), (-0.68, 0.72),
        (-1.00, 0.00), (-0.68, -0.68), (0.00, -0.92), (0.68, -0.68),
    ]
    rings = []
    start_tip = None
    end_tip = None
    for i, p in enumerate(pts_3d):
        pv = Vector(t2b(*p))
        if i == 0 and tip_start:
            start_tip = bm.verts.new(pv)
            continue
        if i == n - 1 and tip_end:
            end_tip = bm.verts.new(pv)
            continue
        if i == 0:
            tang = (Vector(t2b(*pts_3d[1])) - pv).normalized()
        elif i == n - 1:
            tang = (pv - Vector(t2b(*pts_3d[i - 1]))).normalized()
        else:
            tang = (Vector(t2b(*pts_3d[i + 1])) - Vector(t2b(*pts_3d[i - 1]))).normalized()
        rad = pv - ref_v
        rad = rad - tang * rad.dot(tang)
        if rad.length < 1e-4:
            rad = Vector((0, -1, 0))
        else:
            rad.normalize()
        lat = tang.cross(rad).normalized()
        hw = half_ws[i] if isinstance(half_ws, (list, tuple)) else half_ws
        ht = half_ts[i] if isinstance(half_ts, (list, tuple)) else half_ts
        ring = []
        for cw, ct in cs:
            ring.append(bm.verts.new(pv + lat * (cw * hw) + rad * (ct * ht)))
        rings.append(ring)

    m_cs = len(cs)
    for i in range(len(rings) - 1):
        for s in range(m_cs):
            sn = (s + 1) % m_cs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    if start_tip is not None and rings:
        for s in range(m_cs):
            sn = (s + 1) % m_cs
            bm.faces.new((start_tip, rings[0][sn], rings[0][s]))
    elif rings:
        bm.faces.new(list(reversed(rings[0])))
    if end_tip is not None and rings:
        for s in range(m_cs):
            sn = (s + 1) % m_cs
            bm.faces.new((rings[-1][s], rings[-1][sn], end_tip))
    elif rings:
        bm.faces.new(rings[-1])
    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=subsurf)


def add_spherical_rain_hood(name, mat, col, parent,
                            offset=0.056, thickness=0.028, open_deg=67.0,
                            brim_flare=0.048, n_rings=10, n_segs=24):
    """Build a continuous glossy rain hood wrapping smoothly around the back, sides & top of the
    spherical head (HEAD_CY=1.24), wide open in front so the Mole's face & eyes shine cleanly!"""
    bm = bmesh.new()
    # Front opening axis points +Z and slightly upward (+6°) to frame the face & clear chin cleanly
    f_ax = Vector((0.0, 0.105, 0.9945)).normalized()
    u_ax = Vector((0.0, 0.9945, -0.105)).normalized()
    r_ax = Vector((1.0, 0.0, 0.0))

    alpha_max = math.pi - math.radians(open_deg)

    def hood_pt(alpha, phi, rad_off, extra_flare=0.0):
        # Direction from head center (alpha=0 is back pole -f_ax, alpha=alpha_max is front rim)
        d = (-f_ax * math.cos(alpha)
             + (r_ax * math.sin(phi) + u_ax * math.cos(phi)) * math.sin(alpha))
        # Map unit sphere direction onto the plush spherical head ellipsoid + offset
        rx = HEAD_RX + rad_off + extra_flare
        ry = HEAD_RY + rad_off + extra_flare
        rz = HEAD_RZ + rad_off + extra_flare
        x = d.x * rx
        y = HEAD_CY + d.y * ry
        z = d.z * rz
        # Smoothly tuck bottom edge at neck/collar line (y >= 0.79) so it meets raincoat seamlessly!
        if y < 0.79:
            y = 0.79 + (y - 0.79) * 0.12
        return (x, y, z)

    # Back center pole vertices (outer & inner)
    v_back_o = bm.verts.new(t2b(*hood_pt(0.0, 0.0, offset, 0.0)))
    v_back_i = bm.verts.new(t2b(*hood_pt(0.0, 0.0, offset - thickness, 0.0)))

    o_rings = []
    i_rings = []
    for ir in range(1, n_rings + 1):
        t = ir / n_rings
        alpha = alpha_max * t
        # Gentle cute flare on the front hood brim (extra lift on top crown phi≈0)
        rim_t = max(0.0, (t - 0.72) / 0.28) ** 1.4
        o_ring = []
        i_ring = []
        for s in range(n_segs):
            phi = 2.0 * math.pi * s / n_segs
            top_bonus = 0.018 * max(0.0, math.cos(phi))
            fl = (brim_flare + top_bonus) * rim_t
            o_ring.append(bm.verts.new(t2b(*hood_pt(alpha, phi, offset, fl))))
            i_ring.append(bm.verts.new(t2b(*hood_pt(alpha, phi, offset - thickness, fl * 0.65))))
        o_rings.append(o_ring)
        i_rings.append(i_ring)

    # Smooth rolled front edge lip connecting outer rim to inner rim
    mid_rim = []
    for s in range(n_segs):
        phi = 2.0 * math.pi * s / n_segs
        top_bonus = 0.018 * max(0.0, math.cos(phi))
        fl = (brim_flare + top_bonus) * 1.06
        mid_rim.append(bm.verts.new(t2b(*hood_pt(alpha_max + 0.035, phi, offset - thickness * 0.48, fl))))

    # Back pole fans
    for s in range(n_segs):
        sn = (s + 1) % n_segs
        bm.faces.new((v_back_o, o_rings[0][s], o_rings[0][sn]))
        bm.faces.new((v_back_i, i_rings[0][sn], i_rings[0][s]))

    # Shell quads
    for ir in range(len(o_rings) - 1):
        for s in range(n_segs):
            sn = (s + 1) % n_segs
            bm.faces.new((o_rings[ir][s], o_rings[ir + 1][s], o_rings[ir + 1][sn], o_rings[ir][sn]))
            bm.faces.new((i_rings[ir][sn], i_rings[ir + 1][sn], i_rings[ir + 1][s], i_rings[ir][s]))

    # Rolled front lip quads
    for s in range(n_segs):
        sn = (s + 1) % n_segs
        bm.faces.new((o_rings[-1][s], mid_rim[s], mid_rim[sn], o_rings[-1][sn]))
        bm.faces.new((mid_rim[s], i_rings[-1][s], i_rings[-1][sn], mid_rim[sn]))

    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=0)


def add_short_sleeve_cap(prefix, mat, col, parent, trim_mat=None):
    """Crisp short-sleeve shoulder caps cleanly hugging both arm roots with zero swing clipping."""
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        piv = add_empty(f"{prefix}slv_piv_{side}", (sgn * 0.37, 0.64, 0.02), col, parent)
        piv.rotation_euler = Euler((0.08, -sgn * 0.54, 0.0), "XYZ")
        slv_prof = [
            (-0.120, 0.120, 0.112),
            (-0.110, 0.132, 0.122),
            (-0.040, 0.130, 0.120),
            (0.035, 0.120, 0.112),
            (0.088, 0.000, 0.000),
        ]
        # Closed sleeve cup with solid cuff rim
        bm = bmesh.new()
        segs = 14
        o_rings = []
        top_v = bm.verts.new(t2b(0.0, 0.088, 0.0))
        for y, rx, rz in slv_prof[:-1]:
            ring = []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                ring.append(bm.verts.new(t2b(math.sin(a) * rx, y, math.cos(a) * rz)))
            o_rings.append(ring)
        # Inner cuff lip tucked cleanly around arm
        in_ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            in_ring.append(bm.verts.new(t2b(math.sin(a) * 0.100, -0.105, math.cos(a) * 0.094)))
        for ir in range(len(o_rings) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new((o_rings[ir][s], o_rings[ir][sn], o_rings[ir + 1][sn], o_rings[ir + 1][s]))
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((o_rings[-1][s], o_rings[-1][sn], top_v))
            bm.faces.new((in_ring[s], in_ring[sn], o_rings[0][sn], o_rings[0][s]))
        finish_bmesh(bm, f"{prefix}sleeve_{side}", mat, col, parent=piv, pos=(sgn * 0.02, -0.01, 0.015), subsurf=0)

        if trim_mat is not None:
            add_torus(f"{prefix}slv_trim_{side}", (sgn * 0.02, -0.122, 0.015), 0.124, 0.018,
                      trim_mat, major_seg=16, minor_seg=6, col=col, parent=piv)


def add_pleated_skirt_shell(name, y_bot, y_top, mat, col, parent,
                            profile_fn=torso_profile, offset_top=0.044, offset_bot=0.056,
                            flare_bot=0.145, pleat_count=12, pleat_amp=0.020,
                            segs=36, rings_n=6, thickness=0.018):
    """Build a cute flared pleated A-line skirt shell with zero clipping."""
    bm = bmesh.new()
    outer_rings, inner_rings = [], []
    for ir in range(rings_n + 1):
        t = ir / rings_n
        y = y_bot + (y_top - y_bot) * t
        rx, rz = profile_fn(y)
        off = offset_bot + (offset_top - offset_bot) * t
        flare = flare_bot * ((1.0 - t) ** 1.25)
        p_scale = pleat_amp * ((1.0 - t) ** 0.72)
        o_ring, i_ring = [], []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            sa, ca = math.sin(a), math.cos(a)
            pl = p_scale * math.sin(pleat_count * a)
            ro_x = rx + off + flare + pl
            ro_z = rz + off + flare + pl
            ri_x = max(0.06, ro_x - thickness)
            ri_z = max(0.06, ro_z - thickness)
            o_ring.append(bm.verts.new(t2b(sa * ro_x, y, ca * ro_z)))
            i_ring.append(bm.verts.new(t2b(sa * ri_x, y, ca * ri_z)))
        outer_rings.append(o_ring)
        inner_rings.append(i_ring)

    for ir in range(rings_n):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((outer_rings[ir][s], outer_rings[ir][sn], outer_rings[ir + 1][sn], outer_rings[ir + 1][s]))
            bm.faces.new((inner_rings[ir][sn], inner_rings[ir][s], inner_rings[ir + 1][s], inner_rings[ir + 1][sn]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((outer_rings[-1][s], outer_rings[-1][sn], inner_rings[-1][sn], inner_rings[-1][s]))
        bm.faces.new((inner_rings[0][s], inner_rings[0][sn], outer_rings[0][sn], outer_rings[0][s]))
    return finish_bmesh(bm, name, mat, col, parent=parent, subsurf=0)


def build_outfit_overalls(parent, m, col):
    """Outfit 1 (Default): 经典摩尔背带裤装 (1:1 inspired by official 3D Mobile Mole step_62.png).
    Bare light sky-blue spherical head, crisp white crew-neck short-sleeve tee,
    bright denim-blue bib overalls, shoulder straps, gold buttons, front pocket w/ 3D gold 'M',
    and rolled denim cuff hems!"""
    # 1. Crisp white short-sleeve crew-neck T-shirt hugging upper torso + neck ring + sleeves
    add_clothing_shell("ov_tshirt", y_bot=0.46, y_top=0.81, mat=m["white"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.028, offset_bot=0.034, segs=20, rings_n=6)
    add_torus("ov_collar", (0.0, 0.812, 0.0), 0.326, 0.032, m["white"],
              major_seg=20, minor_seg=6, col=col, parent=parent)
    add_short_sleeve_cap("ov_", m["white"], col, parent)

    # 2. Bright denim-blue lower overalls trousers + waist trim + rolled denim cuffs around leg roots
    add_clothing_shell("ov_pants", y_bot=0.22, y_top=0.54, mat=m["denim_blue"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.044, offset_bot=0.052, flare_bot=0.012,
                       segs=22, rings_n=6)
    rx_w, rz_w = torso_profile(0.54)
    seam_obj = add_torus("ov_waist_seam", (0.0, 0.54, 0.0), rx_w + 0.040, 0.015, m["denim_cuff"],
                         major_seg=22, minor_seg=6, col=col, parent=parent)
    seam_obj.scale = (1.0, (rz_w + 0.040) / (rx_w + 0.040), 1.0)
    for sx, side in ((-0.20, "L"), (0.20, "R")):
        add_cyl(f"ov_leg_cuff_{side}", (sx, 0.255, 0.0), 0.148, 0.090, m["denim_blue"],
                verts=14, radius_top=0.160, col=col, parent=parent)
        add_torus(f"ov_roll_hem_{side}", (sx, 0.212, 0.0), 0.144, 0.022, m["denim_cuff"],
                  major_seg=14, minor_seg=6, col=col, parent=parent)

    # 3. Tailored conformal front chest bib + back bib panels
    add_conformal_panel("ov_bib_front", torso_profile, y_bot=0.52, y_top=0.72,
                        ang_center=0.0, half_ang_bot=0.58, half_ang_top=0.45,
                        offset=0.048, thickness=0.022, mat=m["denim_blue"], col=col, parent=parent, n_y=5, n_a=10)
    add_conformal_panel("ov_bib_back", torso_profile, y_bot=0.52, y_top=0.66,
                        ang_center=math.pi, half_ang_bot=0.52, half_ang_top=0.42,
                        offset=0.048, thickness=0.020, mat=m["denim_blue"], col=col, parent=parent, n_y=4, n_a=8)

    # 4. Twin flat woven denim shoulder straps looping smoothly over the white tee
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        rx_f, rz_f = torso_profile(0.70)
        rx_m, rz_m = torso_profile(0.79)
        rx_b, rz_b = torso_profile(0.65)
        af = sgn * 0.40
        ab = math.pi - sgn * 0.36
        pts = [
            (math.sin(af) * (rx_f + 0.050), 0.695, math.cos(af) * (rz_f + 0.050)),
            (math.sin(sgn * 0.56) * (rx_m + 0.048), 0.785, math.cos(sgn * 0.56) * (rz_m + 0.048)),
            (sgn * 0.275, 0.822, 0.02),
            (math.sin(math.pi - sgn * 0.52) * (rx_m + 0.048), 0.780, math.cos(math.pi - sgn * 0.52) * (rz_m + 0.048)),
            (math.sin(ab) * (rx_b + 0.050), 0.645, math.cos(ab) * (rz_b + 0.050)),
        ]
        add_flat_strap(f"ov_strap_{side}", pts, half_w=0.036, half_t=0.012, mat=m["denim_blue"], col=col, parent=parent)

        # Bright golden metal button at front strap-to-bib junction
        bx = math.sin(af) * (rx_f + 0.062)
        bz = math.cos(af) * (rz_f + 0.062)
        add_sphere(f"ov_btn_{side}", (bx, 0.695, bz), 0.032, m["gold"],
                   segs=10, rings=8, scale=(1.0, 1.0, 0.42), col=col, parent=parent,
                   rot_xyz=(-0.22, af, 0.0))

    # 5. Raised front chest pocket + crisp golden 3D 'M' emblem (matching step_62.png 1:1!)
    add_conformal_panel("ov_pocket", torso_profile, y_bot=0.455, y_top=0.645,
                        ang_center=0.0, half_ang_bot=0.33, half_ang_top=0.36,
                        offset=0.062, thickness=0.016, mat=m["denim_blue"], col=col, parent=parent, n_y=4, n_a=8)
    _, rz_p = torso_profile(0.555)
    add_sculpted_letter_M("ov_emblem_M", (0.0, 0.555, rz_p + 0.072), 0.148, m["gold"], col, parent,
                          rot_xyz=(-0.18, 0.0, 0.0))


def build_outfit_student(parent, m, col):
    """Outfit 2: 清爽学生套装 (1:1 Mole Museum #183 recreation).
    Caramel-brown round school bucket hat w/ bright amber hatband, white sailor-collar shirt w/
    golden-yellow trim & sleeve cuffs, sculpted knotted sky-blue neckerchief, golden-yellow shorts!"""
    # 1. Warm caramel-brown school bucket hat + bright amber hatband seated cleanly on spherical head
    hat = add_empty("st_hat_grp", (0.0, 1.52, -0.02), col, parent)
    hat.rotation_euler = Euler((-0.14, 0.0, 0.0), "XYZ")

    # Continuous thick bucket hat dome + downward-flaring curved brim (clears spherical head cleanly!)
    bm_hat = bmesh.new()
    segs = 24
    # (y, r_outer) tracing from inner rim -> outer brim edge -> crown base -> rounded dome top
    hat_loop = [
        (-0.085, 0.445),  # inner edge tucked safely around head
        (-0.118, 0.652),  # wide underside of brim
        (-0.106, 0.684),  # rounded outer brim edge
        (-0.075, 0.668),  # upper brim outer
        (0.015, 0.506),   # brim-to-crown junction
        (0.145, 0.490),   # crown mid
        (0.280, 0.422),   # upper dome curve
        (0.375, 0.268),   # near crown top
    ]
    h_rings = []
    for y, r in hat_loop:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm_hat.verts.new(t2b(math.sin(a) * r, y, math.cos(a) * r * 0.96)))
        h_rings.append(ring)
    top_cap = bm_hat.verts.new(t2b(0.0, 0.415, 0.0))
    bot_cap = bm_hat.verts.new(t2b(0.0, -0.040, 0.0))
    for ir in range(len(h_rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm_hat.faces.new((h_rings[ir][s], h_rings[ir][sn], h_rings[ir + 1][sn], h_rings[ir + 1][s]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm_hat.faces.new((h_rings[-1][s], h_rings[-1][sn], top_cap))
        bm_hat.faces.new((bot_cap, h_rings[0][sn], h_rings[0][s]))
    finish_bmesh(bm_hat, "st_bucket_hat", m["student_hat_brown"], col, parent=hat, subsurf=0)

    # Bright amber-yellow school hatband hugging crown cleanly above brim
    add_cyl("st_hat_band", (0.0, 0.080, 0.0), 0.508, 0.095, m["student_band_amber"],
            verts=24, radius_top=0.494, col=col, parent=hat)
    # Subtle golden-amber rim piping around the outer brim edge (matches #183 crisp highlight!)
    add_torus("st_hat_brim_trim", (0.0, -0.096, 0.0), 0.668, 0.015, m["student_band_amber"],
              major_seg=24, minor_seg=6, col=col, parent=hat)

    # 2. Crisp white short-sleeve sailor-collar shirt + yellow sleeve cuff trim
    add_clothing_shell("st_shirt", y_bot=0.45, y_top=0.81, mat=m["white"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.030, offset_bot=0.038, segs=20, rings_n=6)
    add_torus("st_neck_ring", (0.0, 0.810, 0.0), 0.328, 0.028, m["white"],
              major_seg=20, minor_seg=6, col=col, parent=parent)
    add_short_sleeve_cap("st_", m["white"], col, parent, trim_mat=m["student_band_amber"])

    # 3. Iconic Sailor Collar (square back flap + front V-lapels + golden-yellow border stripes!)
    add_conformal_panel("st_sailor_back", torso_profile, y_bot=0.58, y_top=0.80,
                        ang_center=math.pi, half_ang_bot=0.72, half_ang_top=0.86,
                        offset=0.052, thickness=0.018, mat=m["white"], col=col, parent=parent, n_y=4, n_a=10)
    # Front left & right sailor collar lapels meeting at chest V
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        lap_pts = [
            (sgn * 0.025, 0.675, 0.398),
            (sgn * 0.185, 0.725, 0.352),
            (sgn * 0.335, 0.770, 0.210),
            (sgn * 0.345, 0.795, 0.000),
            (sgn * 0.310, 0.785, -0.195),
        ]
        add_flat_strap(f"st_lapel_{side}", lap_pts, half_w=0.056, half_t=0.014, mat=m["white"], col=col, parent=parent)
        # Golden-yellow sailor collar stripe tracing cleanly along outer edge of lapel
        stripe_pts = [
            (sgn * 0.030, 0.658, 0.418),
            (sgn * 0.198, 0.706, 0.368),
            (sgn * 0.356, 0.754, 0.216),
            (sgn * 0.365, 0.780, 0.000),
        ]
        add_curved_tube(f"st_lapel_trim_{side}", stripe_pts, 0.016, m["student_band_amber"], col, parent, segs=6)

    # Golden-yellow border along bottom edge of back sailor flap
    rx_sb, rz_sb = torso_profile(0.585)
    sb_pts = []
    for i in range(9):
        a = math.pi - 0.72 + 1.44 * i / 8.0
        sb_pts.append((math.sin(a) * (rx_sb + 0.058), 0.585, math.cos(a) * (rz_sb + 0.058)))
    add_curved_tube("st_sailor_back_trim", sb_pts, 0.015, m["student_band_amber"], col, parent, segs=6)

    # 4. Sculpted knotted sky-blue neckerchief draped cleanly on chest (matches #183!)
    _, rz_k = torso_profile(0.66)
    # Plump chunky knot right at sailor V
    add_sphere("st_tie_knot", (0.0, 0.665, rz_k + 0.062), 0.072, m["student_tie_sky"],
               segs=12, rings=8, scale=(1.22, 0.88, 0.80), col=col, parent=parent)
    # Two fuller soft sculpted teardrop ribbon tails hanging cheerfully down chest
    tail1_pts = [
        (0.010, 0.635, rz_k + 0.060),
        (0.025, 0.560, torso_profile(0.560)[1] + 0.064),
        (0.048, 0.470, torso_profile(0.470)[1] + 0.066),
        (0.066, 0.395, torso_profile(0.395)[1] + 0.062),
    ]
    add_curved_tube("st_tie_tail_R", tail1_pts, [0.052, 0.070, 0.062, 0.014], m["student_tie_sky"], col, parent, segs=8, subsurf=1)
    tail2_pts = [
        (-0.016, 0.630, rz_k + 0.055),
        (-0.068, 0.565, torso_profile(0.565)[1] + 0.058),
        (-0.118, 0.495, torso_profile(0.495)[1] + 0.054),
    ]
    add_curved_tube("st_tie_tail_L", tail2_pts, [0.044, 0.056, 0.014], m["student_tie_sky"], col, parent, segs=8, subsurf=1)

    # 5. Cheerful golden-yellow shorts hugging lower torso + leg cuffs
    add_clothing_shell("st_shorts", y_bot=0.22, y_top=0.49, mat=m["student_shorts_yellow"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.044, offset_bot=0.052, flare_bot=0.012,
                       segs=22, rings_n=6)
    for sx, side in ((-0.20, "L"), (0.20, "R")):
        add_cyl(f"st_short_leg_{side}", (sx, 0.252, 0.0), 0.146, 0.088, m["student_shorts_yellow"],
                verts=14, radius_top=0.158, col=col, parent=parent)


def build_outfit_molele(parent, m, col):
    """Outfit 3: 摩乐乐元气马甲装 (1:1 classic 2D Molele everyday vest outfit, step_36.png).
    Bare light sky-blue spherical head, crisp white tee, sunny golden-amber open vest w/ twin
    pockets & dark-brown buttons, iconic crimson-red adventurer neckerchief scarf, warm brown
    casual shorts & leather belt with round golden buckle!"""
    # 1. Crisp white everyday short-sleeve tee + shoulder sleeve caps
    add_clothing_shell("ml_tee", y_bot=0.41, y_top=0.81, mat=m["white"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.028, offset_bot=0.036, segs=20, rings_n=6)
    add_short_sleeve_cap("ml_", m["white"], col, parent)

    # 2. Sunny golden-amber open-front casual vest showing white tee stripe down center front
    add_clothing_shell("ml_vest", y_bot=0.43, y_top=0.78, mat=m["molele_vest_amber"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.046, offset_bot=0.052,
                       open_front_ang=math.radians(22.0), thickness=0.022, segs=20, rings_n=6)
    # Twin pocket flaps + dark-brown buttons on both sides of the golden vest (exact step_36 detail!)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        ang_p = sgn * 0.62
        rx_p, rz_p = torso_profile(0.52)
        px = math.sin(ang_p) * (rx_p + 0.058)
        pz = math.cos(ang_p) * (rz_p + 0.058)
        add_box(f"ml_pocket_{side}", (px, 0.515, pz), (0.125, 0.095, 0.032),
                m["molele_vest_amber"], col, parent, rot_xyz=(-0.08, ang_p, 0.0), bevel=0.010)
        add_box(f"ml_pkt_flap_{side}", (px * 1.01, 0.558, pz * 1.01), (0.132, 0.026, 0.036),
                m["molele_belt_leather"], col, parent, rot_xyz=(-0.08, ang_p, 0.0), bevel=0.006)
        for bi, by in enumerate((0.52, 0.61)):
            rx_b, rz_b = torso_profile(by)
            ang_b = sgn * 0.45
            add_sphere(f"ml_btn_{side}_{bi}",
                       (math.sin(ang_b) * (rx_b + 0.058), by, math.cos(ang_b) * (rz_b + 0.058)),
                       0.022, m["molele_belt_leather"], segs=8, rings=6, scale=(1.0, 1.0, 0.48),
                       col=col, parent=parent, rot_xyz=(-0.10, ang_b, 0.0))

    # 3. Iconic bright crimson-red adventurer neckerchief scarf (cozy neck wrap + front bandana triangle!)
    add_torus("ml_scarf_neck", (0.0, 0.805, -0.005), 0.348, 0.050, m["molele_scarf_red"],
              major_seg=22, minor_seg=8, col=col, parent=parent)
    add_conformal_panel("ml_scarf_front", torso_profile, y_bot=0.562, y_top=0.795,
                        ang_center=0.0, half_ang_bot=0.05, half_ang_top=0.66,
                        offset=0.066, offset_top=0.062, thickness=0.024,
                        mat=m["molele_scarf_red"], col=col, parent=parent, n_y=5, n_a=10)
    # Cute knotted tuck at scarf center
    _, rz_sn = torso_profile(0.75)
    add_sphere("ml_scarf_knot", (0.0, 0.755, rz_sn + 0.070), 0.056, m["molele_scarf_red"],
               segs=10, rings=8, scale=(1.22, 0.78, 0.75), col=col, parent=parent)

    # 4. Warm brown casual shorts + dark leather waist belt + round golden ring buckle (step_36 1:1!)
    add_clothing_shell("ml_shorts", y_bot=0.22, y_top=0.44, mat=m["molele_pants_brown"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.044, offset_bot=0.052, flare_bot=0.012,
                       segs=22, rings_n=5)
    for sx, side in ((-0.20, "L"), (0.20, "R")):
        add_cyl(f"ml_short_leg_{side}", (sx, 0.250, 0.0), 0.146, 0.088, m["molele_pants_brown"],
                verts=14, radius_top=0.158, col=col, parent=parent)

    rx_w, rz_w = torso_profile(0.43)
    belt_obj = add_torus("ml_belt", (0.0, 0.43, 0.0), rx_w + 0.046, 0.036, m["molele_belt_leather"],
                         major_seg=24, minor_seg=8, col=col, parent=parent)
    belt_obj.scale = (1.0, (rz_w + 0.046) / (rx_w + 0.046), 1.0)
    # Bold round golden belt buckle front-center
    add_torus("ml_buckle_ring", (0.0, 0.43, rz_w + 0.072), 0.062, 0.021, m["molele_buckle_gold"],
              major_seg=16, minor_seg=6, col=col, parent=parent, rot_x=math.pi * 0.5)
    add_box("ml_buckle_pin", (0.0, 0.43, rz_w + 0.080), (0.072, 0.020, 0.020),
            m["molele_buckle_gold"], col, parent, bevel=0.004)


def build_outfit_summer(parent, m, col):
    """Outfit 4: 夏日郊游套装 (1:1 Mole Museum #334 recreation).
    Soft lavender-blue short bob hair w/ bangs, jaunty tilted cream summer bucket sunhat w/
    cream bow & sky-blue ribbon band & streamers, white sleeveless V-neck summer top w/ sky-blue
    scalloped neckline & cream waist ribbon, flared pleated sky-blue polka-dot skirt!"""
    # 1. Soft lavender-blue short bob hair framing the light sky-blue spherical head cleanly
    add_clothing_shell(
        "sm_hair_bob", y_bot=0.88, y_top=1.62, mat=m["summer_hair_lav"], col=col, parent=parent,
        profile_fn=head_profile_world, offset_top=0.036, offset_bot=0.058, flare_bot=0.054,
        segs=22, rings_n=8, open_front_ang=math.radians(52.0), thickness=0.036, subsurf=0,
    )
    # Smooth lavender crown dome covering upper head sphere
    add_sphere("sm_hair_crown", (0.0, 1.49, -0.015), 0.515, m["summer_hair_lav"],
               segs=20, rings=10, scale=(1.06, 0.62, 1.04), col=col, parent=parent)
    # Cute softly parted lavender forehead bangs above eyes
    bang_specs = [
        (-0.31, 1.505, 0.37, 0.125, 0.28),
        (-0.15, 1.545, 0.44, 0.118, 0.14),
        (0.02, 1.552, 0.46, 0.116, -0.05),
        (0.18, 1.540, 0.43, 0.118, -0.18),
        (0.32, 1.505, 0.36, 0.125, -0.28),
    ]
    for i, (bx, by, bz, br, rz) in enumerate(bang_specs):
        add_sphere(f"sm_bang_{i}", (bx, by, bz), br, m["summer_hair_lav"],
                   segs=10, rings=8, scale=(1.08, 1.15, 0.46), col=col, parent=parent,
                   rot_xyz=(-0.34, bx * 0.82, rz))
    # Soft cheek-framing bob curls flicking gently inward on left & right lower cheeks
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        add_sphere(f"sm_bob_curl_{side}", (sgn * 0.46, 1.00, 0.22), 0.135, m["summer_hair_lav"],
                   segs=10, rings=8, scale=(0.62, 1.22, 0.85), col=col, parent=parent,
                   rot_xyz=(0.12, sgn * 0.35, -sgn * 0.22))

    # 2. Jaunty tilted cream summer bucket sunhat w/ cream bow & sky-blue ribbon band + streamers!
    hat = add_empty("sm_sunhat_grp", (-0.11, 1.65, 0.025), col, parent)
    hat.rotation_euler = Euler((-0.10, -0.28, 0.0), "XYZ")  # tilted jauntily to viewer's left (-X)!

    # Cute soft cream bucket sunhat crown + gentle curved brim (slightly fuller for iconic #334 charm!)
    bm_sh = bmesh.new()
    segs = 22
    sh_loop = [
        (-0.042, 0.315),
        (-0.048, 0.485),  # crisp brim outer
        (-0.014, 0.498),  # slightly upturned cream brim lip
        (0.030, 0.405),   # crown base
        (0.235, 0.348),   # gently tapered bucket crown
        (0.298, 0.285),   # rounded crown top shoulder
    ]
    s_rings = []
    for y, r in sh_loop:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm_sh.verts.new(t2b(math.sin(a) * r, y, math.cos(a) * r * 0.96)))
        s_rings.append(ring)
    top_sh = bm_sh.verts.new(t2b(0.0, 0.315, 0.0))
    bot_sh = bm_sh.verts.new(t2b(0.0, -0.025, 0.0))
    for ir in range(len(s_rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm_sh.faces.new((s_rings[ir][s], s_rings[ir][sn], s_rings[ir + 1][sn], s_rings[ir + 1][s]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm_sh.faces.new((s_rings[-1][s], s_rings[-1][sn], top_sh))
        bm_sh.faces.new((bot_sh, s_rings[0][sn], s_rings[0][s]))
    finish_bmesh(bm_sh, "sm_sunhat_body", m["summer_hat_cream"], col, parent=hat, subsurf=0)

    # Sky-blue ribbon band around crown base
    add_cyl("sm_hat_ribbon", (0.0, 0.072, 0.0), 0.410, 0.075, m["summer_ribbon_sky"],
            verts=22, radius_top=0.394, col=col, parent=hat)
    # Plump cream fabric bow + sky-blue scalloped accent on front-left of sunhat (matches #334!)
    bow_grp = add_empty("sm_hat_bow", (-0.11, 0.125, 0.392), col, hat)
    bow_grp.rotation_euler = Euler((-0.12, 0.0, -0.28), "XYZ")
    add_sphere("sm_bow_knot", (0.0, 0.0, 0.012), 0.050, m["summer_hat_cream"], segs=10, rings=8, col=col, parent=bow_grp)
    add_sphere("sm_bow_L", (-0.110, 0.016, 0.0), 0.088, m["summer_hat_cream"], segs=10, rings=8,
               scale=(1.22, 0.72, 0.45), col=col, parent=bow_grp, rot_xyz=(0.0, 0.18, 0.20))
    add_sphere("sm_bow_R", (0.110, 0.016, 0.0), 0.088, m["summer_hat_cream"], segs=10, rings=8,
               scale=(1.22, 0.72, 0.45), col=col, parent=bow_grp, rot_xyz=(0.0, -0.18, -0.20))
    add_sphere("sm_bow_flower", (-0.03, 0.078, -0.008), 0.058, m["summer_ribbon_sky"], segs=10, rings=8,
               scale=(1.18, 0.78, 0.45), col=col, parent=bow_grp)

    # Trailing sky-blue ribbon streamers draping gracefully down the left side of the lavender bob!
    st1 = [(-0.37, -0.02, 0.20), (-0.46, -0.18, 0.22), (-0.49, -0.38, 0.20)]
    st2 = [(-0.33, -0.02, 0.25), (-0.40, -0.16, 0.28), (-0.41, -0.32, 0.26)]
    add_curved_tube("sm_ribbon_tail1", st1, [0.032, 0.028, 0.015], m["summer_ribbon_sky"], col, hat, segs=6)
    add_curved_tube("sm_ribbon_tail2", st2, [0.026, 0.024, 0.013], m["summer_ribbon_sky"], col, hat, segs=6)

    # 3. Crisp white sleeveless V-neck summer top + sky-blue scalloped neckline + cream waist ribbon
    add_clothing_shell("sm_bodice", y_bot=0.49, y_top=0.80, mat=m["white"], col=col, parent=parent,
                       profile_fn=torso_profile, offset_top=0.030, offset_bot=0.038, segs=20, rings_n=6)
    # Cute white-and-cream shoulder ruffle bands hugging upper shoulders (matches #334!)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        piv = add_empty(f"sm_shld_piv_{side}", (sgn * 0.37, 0.66, 0.02), col, parent)
        piv.rotation_euler = Euler((0.08, -sgn * 0.54, 0.0), "XYZ")
        add_torus(f"sm_shld_band_{side}", (sgn * 0.015, -0.035, 0.012), 0.122, 0.024,
                  m["summer_hat_cream"], major_seg=14, minor_seg=6, col=col, parent=piv)
        # V-neck crisp cream lapel edges framing the sky-blue scallop
        v_pts = [
            (0.0, 0.655, torso_profile(0.655)[1] + 0.048),
            (sgn * 0.11, 0.725, torso_profile(0.725)[1] + 0.044),
            (sgn * 0.21, 0.790, torso_profile(0.790)[1] + 0.038),
        ]
        add_curved_tube(f"sm_vneck_{side}", v_pts, 0.016, m["summer_hat_cream"], col, parent, segs=6)

    # Soft sky-blue scalloped neckline trim tucked neatly inside the front V-neck!
    for si, ang_s in enumerate((-0.26, -0.13, 0.0, 0.13, 0.26)):
        sy = 0.735 - 0.022 * math.cos(ang_s * 4.0)
        rx_s, rz_s = torso_profile(sy)
        add_sphere(f"sm_scallop_{si}",
                   (math.sin(ang_s) * (rx_s + 0.046), sy, math.cos(ang_s) * (rz_s + 0.046)),
                   0.033, m["summer_ribbon_sky"], segs=8, rings=6, scale=(1.0, 0.9, 0.55),
                   col=col, parent=parent)

    # Cream waist ribbon sash wrapping cleanly (elliptical fit!) at y=0.50 + cute back bow!
    rx_w, rz_w = torso_profile(0.50)
    wrib_obj = add_torus("sm_waist_ribbon", (0.0, 0.50, 0.0), rx_w + 0.048, 0.028, m["summer_hat_cream"],
                         major_seg=24, minor_seg=6, col=col, parent=parent)
    wrib_obj.scale = (1.0, (rz_w + 0.048) / (rx_w + 0.048), 1.0)
    add_sphere("sm_back_bow_L", (-0.085, 0.50, -(rz_w + 0.068)), 0.056, m["summer_hat_cream"],
               segs=10, rings=6, scale=(1.25, 0.75, 0.45), col=col, parent=parent, rot_xyz=(0, 0, 0.22))
    add_sphere("sm_back_bow_R", (0.085, 0.50, -(rz_w + 0.068)), 0.056, m["summer_hat_cream"],
               segs=10, rings=6, scale=(1.25, 0.75, 0.45), col=col, parent=parent, rot_xyz=(0, 0, -0.22))

    # 4. Flared 12-pleat sky-blue polka-dot skirt hugging lower torso cleanly!
    add_pleated_skirt_shell(
        "sm_pleated_skirt", y_bot=0.20, y_top=0.50, mat=m["summer_skirt_sky"], col=col, parent=parent,
        profile_fn=torso_profile, offset_top=0.044, offset_bot=0.056, flare_bot=0.145,
        pleat_count=12, pleat_amp=0.020, segs=36, rings_n=6, thickness=0.018,
    )
    # 16 flush cheerful deeper-blue polka dots in 2 staggered rings all 360° around the skirt!
    dot_rings = [
        (0.395, 8, 0.0, 0.042),
        (0.285, 8, math.pi / 8.0, 0.048),
    ]
    for ri, (dy, n_dots, ph, dr) in enumerate(dot_rings):
        t_s = (dy - 0.20) / (0.50 - 0.20)
        rx_d, rz_d = torso_profile(dy)
        off_d = 0.056 + (0.044 - 0.056) * t_s + 0.145 * ((1.0 - t_s) ** 1.25)
        p_scale = 0.020 * ((1.0 - t_s) ** 0.72)
        for di in range(n_dots):
            a = ph + 2.0 * math.pi * di / n_dots
            pl = p_scale * math.sin(12.0 * a)
            px = math.sin(a) * (rx_d + off_d + pl + 0.004)
            pz = math.cos(a) * (rz_d + off_d + pl + 0.004)
            add_sphere(f"sm_dot_{ri}_{di}", (px, dy, pz), dr, m["summer_dot_blue"],
                       segs=8, rings=6, scale=(1.0, 1.0, 0.28), col=col, parent=parent,
                       rot_xyz=(-0.22, a, 0.0))


def build_outfit_raincoat(parent, m, col):
    """Outfit 5 (v4 NEW): 小黄鸭雨衣套装 — perfect for Rainy Weather mode!
    Glossy sunny-yellow wide-open rain hood w/ cute yellow duck-ear tabs & tiny orange visor beak
    accent, matching glossy yellow A-line raincoat shell, crisp white buttons & pocket trims,
    cheerful folded rain-collar & hood drawstrings!"""
    # 1. Glossy bright sunny-yellow rain hood wrapping smoothly around back/sides/top of head
    add_spherical_rain_hood(
        "rc_hood", m["raincoat_yellow"], col, parent,
        offset=0.056, thickness=0.028, open_deg=68.0, brim_flare=0.050, n_rings=9, n_segs=24,
    )
    # Two adorable plump yellow duck-wing/ear tabs perched neatly on upper-left & upper-right of hood
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        add_sphere(f"rc_duck_ear_{side}", (sgn * 0.41, 1.66, -0.02), 0.115, m["raincoat_yellow"],
                   segs=12, rings=8, scale=(1.18, 0.72, 0.56), col=col, parent=parent,
                   rot_xyz=(0.06, -sgn * 0.18, sgn * 0.58))
    # Tiny cute rounded duck-beak visor accent peeking cleanly from the top front hood brim!
    add_sphere("rc_duck_bill", (0.0, 1.775, 0.295), 0.115, m["raincoat_orange"],
               segs=14, rings=8, scale=(1.35, 0.34, 0.85), col=col, parent=parent,
               rot_xyz=(0.24, 0.0, 0.0))

    # 2. Glossy yellow A-line raincoat shell hugging torso cleanly + crisp white hem piping
    add_clothing_shell(
        "rc_coat", y_bot=0.22, y_top=0.81, mat=m["raincoat_yellow"], col=col, parent=parent,
        profile_fn=torso_profile, offset_top=0.042, offset_bot=0.060, flare_bot=0.112,
        segs=22, rings_n=7, thickness=0.022,
    )
    # White piping ring around flared raincoat bottom hem
    rx_hb, rz_hb = torso_profile(0.225)
    hem_ring = add_torus("rc_hem_trim", (0.0, 0.225, 0.0), rx_hb + 0.168, 0.017, m["raincoat_white"],
                         major_seg=22, minor_seg=6, col=col, parent=parent)
    hem_ring.scale = (1.0, (rz_hb + 0.168) / (rx_hb + 0.168), 1.0)

    # 3. Cheerful yellow rain-collar + glossy yellow short raincoat sleeves w/ white cuffs
    add_torus("rc_collar", (0.0, 0.812, -0.005), 0.352, 0.048, m["raincoat_yellow"],
              major_seg=22, minor_seg=8, col=col, parent=parent)
    add_short_sleeve_cap("rc_", m["raincoat_yellow"], col, parent, trim_mat=m["raincoat_white"])

    # Two cute yellow hood drawstrings with glossy white toggle beads at front collar
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        rx_c, rz_c = torso_profile(0.75)
        d_pts = [
            (sgn * 0.115, 0.790, torso_profile(0.79)[1] + 0.056),
            (sgn * 0.125, 0.720, torso_profile(0.72)[1] + 0.064),
            (sgn * 0.130, 0.655, torso_profile(0.655)[1] + 0.066),
        ]
        add_curved_tube(f"rc_string_{side}", d_pts, 0.012, m["raincoat_white"], col, parent, segs=6)
        add_sphere(f"rc_bead_{side}", d_pts[-1], 0.025, m["raincoat_white"], segs=8, rings=6, col=col, parent=parent)

    # 4. Raised front center placket + 3 crisp white round rain-buttons down the front!
    def rc_surface(y):
        rx, rz = torso_profile(y)
        t_r = max(0.0, min(1.0, (y - 0.22) / (0.81 - 0.22)))
        off_r = 0.060 + (0.042 - 0.060) * t_r + 0.112 * ((1.0 - t_r) ** 1.55)
        return (rx + off_r, rz + off_r)

    add_conformal_panel("rc_placket", rc_surface, y_bot=0.23, y_top=0.79,
                        ang_center=0.0, half_ang_bot=0.10, half_ang_top=0.13,
                        offset=0.010, thickness=0.012, mat=m["raincoat_yellow"], col=col, parent=parent, n_y=6, n_a=4)
    for bi, by in enumerate((0.66, 0.51, 0.36)):
        _, rz_b = rc_surface(by)
        add_sphere(f"rc_btn_{bi}", (0.0, by, rz_b + 0.016), 0.036, m["raincoat_white"],
                   segs=10, rings=8, scale=(1.0, 1.0, 0.42), col=col, parent=parent, rot_xyz=(-0.12, 0.0, 0.0))

    # 5. Twin cute angled raincoat pockets on lower front with crisp white pocket trim flaps!
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        ang_p = sgn * 0.54
        rx_p, rz_p = rc_surface(0.37)
        px = math.sin(ang_p) * (rx_p + 0.008)
        pz = math.cos(ang_p) * (rz_p + 0.008)
        add_box(f"rc_pocket_{side}", (px, 0.365, pz), (0.145, 0.115, 0.032),
                m["raincoat_yellow"], col, parent, rot_xyz=(-0.16, ang_p, 0.0), bevel=0.012)
        add_box(f"rc_pkt_trim_{side}", (px * 1.01, 0.415, pz * 1.01), (0.154, 0.026, 0.038),
                m["raincoat_white"], col, parent, rot_xyz=(-0.16, ang_p, 0.0), bevel=0.007)


def build_outfit_hoodie(parent, m, col):
    """Outfit 6 (v4 NEW): 奶白草莓卫衣休闲装!
    Cozy soft cream-white hoodie pullover w/ pink-coral ribbed cuffs & hem, twin drawstrings +
    pom-poms, sculpted 3D red strawberry + green leaf patch on chest/pocket, relaxed folded hood
    resting cleanly behind the neck (-Z), and casual sky-denim shorts!"""
    # 1. Cozy soft cream-white hoodie pullover torso shell + pink-coral ribbed cuffs & hem
    add_clothing_shell(
        "hd_body", y_bot=0.38, y_top=0.81, mat=m["hoodie_cream"], col=col, parent=parent,
        profile_fn=torso_profile, offset_top=0.036, offset_bot=0.052, flare_bot=0.016,
        segs=22, rings_n=6, thickness=0.024,
    )
    add_short_sleeve_cap("hd_", m["hoodie_cream"], col, parent, trim_mat=m["hoodie_coral"])
    # Soft pink-coral ribbed bottom hem band hugging waist cleanly
    rx_h, rz_h = torso_profile(0.39)
    hem_obj = add_torus("hd_rib_hem", (0.0, 0.388, 0.0), rx_h + 0.050, 0.028, m["hoodie_coral"],
                        major_seg=22, minor_seg=8, col=col, parent=parent)
    hem_obj.scale = (1.0, (rz_h + 0.050) / (rx_h + 0.050), 1.0)

    # 2. Relaxed folded cream hood resting cleanly behind the neck (-Z, zero head clipping!)
    add_torus("hd_neck_collar", (0.0, 0.806, -0.008), 0.342, 0.044, m["hoodie_cream"],
              major_seg=22, minor_seg=8, col=col, parent=parent)
    # Plump folded hood drape resting across the upper back (y=0.61..0.80, centered on -Z)
    add_conformal_panel(
        "hd_back_hood", torso_profile, y_bot=0.60, y_top=0.80,
        ang_center=math.pi, half_ang_bot=0.72, half_ang_top=1.08,
        offset=0.088, offset_top=0.068, thickness=0.042,
        mat=m["hoodie_cream"], col=col, parent=parent, n_y=5, n_a=12, subsurf=1,
    )
    # Soft pink-coral inner hood lining peek curving neatly along the upper folded rim
    lining_pts = []
    for i in range(9):
        a = math.pi - 0.96 + 1.92 * i / 8.0
        rx_l, rz_l = torso_profile(0.785)
        lining_pts.append((math.sin(a) * (rx_l + 0.064), 0.785, math.cos(a) * (rz_l + 0.064)))
    add_curved_tube("hd_hood_lining", lining_pts, 0.022, m["hoodie_coral"], col, parent, segs=6)

    # 3. Two cute cream hoodie drawstrings with tiny white/coral pom-poms on chest
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        s_pts = [
            (sgn * 0.095, 0.790, torso_profile(0.79)[1] + 0.046),
            (sgn * 0.108, 0.720, torso_profile(0.72)[1] + 0.056),
            (sgn * 0.112, 0.655, torso_profile(0.655)[1] + 0.058),
        ]
        add_curved_tube(f"hd_string_{side}", s_pts, 0.011, m["hoodie_coral"], col, parent, segs=6)
        add_sphere(f"hd_pom_{side}", s_pts[-1], 0.028, m["white"], segs=8, rings=6, col=col, parent=parent)

    # 4. Cozy kangaroo front pocket + charming sculpted 3D strawberry + green leaf patch!
    add_conformal_panel(
        "hd_pocket", torso_profile, y_bot=0.415, y_top=0.565,
        ang_center=0.0, half_ang_bot=0.52, half_ang_top=0.40,
        offset=0.066, offset_top=0.060, thickness=0.018,
        mat=m["hoodie_cream"], col=col, parent=parent, n_y=4, n_a=10,
    )
    # Pink-coral piping along top edge of front pocket
    p_pts = []
    rx_pt, rz_pt = torso_profile(0.565)
    for i in range(7):
        a = -0.39 + 0.78 * i / 6.0
        p_pts.append((math.sin(a) * (rx_pt + 0.064), 0.565, math.cos(a) * (rz_pt + 0.064)))
    add_curved_tube("hd_pocket_trim", p_pts, 0.011, m["hoodie_coral"], col, parent, segs=6)

    # Sculpted 3D red strawberry + 3 green calyx leaves + cute seed dots centered on chest/pocket!
    _, rz_sb = torso_profile(0.525)
    sb_grp = add_empty("hd_strawberry", (0.0, 0.530, rz_sb + 0.072), col, parent)
    sb_grp.rotation_euler = Euler((-0.14, 0.0, 0.0), "XYZ")
    berry_prof = [
        (-0.078, 0.000, 0.000),
        (-0.064, 0.032, 0.018),
        (-0.024, 0.066, 0.026),
        (0.028, 0.078, 0.028),
        (0.064, 0.060, 0.022),
        (0.078, 0.000, 0.000),
    ]
    add_lathe_mesh("hd_berry_body", berry_prof, m["strawberry_red"], col, parent=sb_grp, segs=12, subsurf=1)
    # 3 cute green calyx leaves crowning the strawberry
    for li, (lx, lz_rot) in enumerate(((-0.036, 0.55), (0.0, 0.0), (0.036, -0.55))):
        add_sphere(f"hd_berry_leaf_{li}", (lx, 0.074, 0.010), 0.028, m["strawberry_leaf"],
                   segs=8, rings=6, scale=(1.15, 0.55, 0.45), col=col, parent=sb_grp,
                   rot_xyz=(0.0, 0.0, lz_rot))
    # Tiny golden strawberry seed dots
    for si, (sx, sy) in enumerate(((-0.032, 0.025), (0.032, 0.025), (0.0, 0.005), (-0.020, -0.028), (0.020, -0.028))):
        add_sphere(f"hd_berry_seed_{si}", (sx, sy, 0.026), 0.007, m["strawberry_seed"],
                   segs=6, rings=4, col=col, parent=sb_grp)

    # 5. Casual soft sky-denim shorts below hoodie
    add_clothing_shell(
        "hd_shorts", y_bot=0.22, y_top=0.41, mat=m["sky_denim"], col=col, parent=parent,
        profile_fn=torso_profile, offset_top=0.042, offset_bot=0.050, flare_bot=0.012,
        segs=20, rings_n=5,
    )
    for sx, side in ((-0.20, "L"), (0.20, "R")):
        add_cyl(f"hd_short_leg_{side}", (sx, 0.250, 0.0), 0.146, 0.088, m["sky_denim"],
                verts=14, radius_top=0.158, col=col, parent=parent)


def build_outfit_sailor(parent, m, col):
    """Outfit 7 (v4 NEW): 经典蓝白海魂衫水手装!
    Crisp white sailor cap w/ upturned navy-blue band & tiny gold star emblem, classic
    navy-and-white horizontal-striped Breton sailor T-shirt, white short sleeves w/ navy trim,
    bright crimson-red knotted sailor bow-tie, and crisp navy casual shorts!"""
    # 1. Crisp white sailor cap perched jauntily on the spherical head!
    cap = add_empty("sl_cap_grp", (0.0, 1.63, -0.02), col, parent)
    cap.rotation_euler = Euler((-0.11, -0.10, 0.0), "XYZ")

    # Rounded white sailor crown dome sitting cleanly atop spherical head
    crown_prof = [
        (-0.04, 0.000, 0.000),
        (-0.02, 0.360, 0.348),
        (0.08, 0.388, 0.376),
        (0.18, 0.362, 0.350),
        (0.24, 0.240, 0.232),
        (0.265, 0.000, 0.000),
    ]
    add_lathe_mesh("sl_cap_crown", crown_prof, m["white"], col, parent=cap, segs=22, subsurf=0)

    # Crisp upturned navy-blue sailor brim cuff hugging the lower cap perimeter!
    brim_prof = [
        (-0.045, 0.348, 0.336),
        (-0.032, 0.435, 0.422),
        (0.035, 0.468, 0.454),
        (0.115, 0.455, 0.440),
        (0.130, 0.415, 0.402),
        (0.105, 0.375, 0.364),
    ]
    add_lathe_mesh("sl_cap_band", brim_prof, m["sailor_navy"], col, parent=cap, segs=22, subsurf=0)
    # Crisp white top rim piping along the upturned navy sailor band
    add_torus("sl_cap_piping", (0.0, 0.125, 0.0), 0.442, 0.015, m["white"],
              major_seg=22, minor_seg=6, col=col, parent=cap)
    # Tiny gleaming golden 5-point star emblem centered on front navy sailor band!
    add_star_3d("sl_cap_star", (0.0, 0.055, 0.468), 0.068, m["gold"], col, cap)
    # Two cute short navy cap ribbons trailing at the back of the sailor cap
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        r_pts = [
            (sgn * 0.06, -0.01, -0.42),
            (sgn * 0.11, -0.14, -0.48),
            (sgn * 0.15, -0.26, -0.50),
        ]
        add_curved_tube(f"sl_cap_ribbon_{side}", r_pts, [0.026, 0.028, 0.014], m["sailor_navy"], col, cap, segs=6)

    # 2. Classic navy-and-white striped Breton sailor T-shirt + white sleeves w/ navy cuffs
    add_clothing_shell(
        "sl_tee", y_bot=0.43, y_top=0.81, mat=m["white"], col=col, parent=parent,
        profile_fn=torso_profile, offset_top=0.030, offset_bot=0.038, segs=22, rings_n=6,
    )
    add_torus("sl_neck_ring", (0.0, 0.812, 0.0), 0.330, 0.030, m["white"],
              major_seg=20, minor_seg=6, col=col, parent=parent)
    add_short_sleeve_cap("sl_", m["white"], col, parent, trim_mat=m["sailor_navy"])

    # 3 crisp sculpted conformal horizontal navy-blue Breton stripes wrapping cleanly 360°!
    for si, (sy0, sy1) in enumerate(((0.700, 0.742), (0.595, 0.637), (0.490, 0.532))):
        add_clothing_shell(
            f"sl_stripe_{si}", y_bot=sy0, y_top=sy1, mat=m["sailor_navy"], col=col, parent=parent,
            profile_fn=torso_profile, offset_top=0.041, offset_bot=0.043,
            segs=22, rings_n=2, thickness=0.012,
        )

    # 3. Bright crimson-red knotted sailor bow-tie right at the front collar!
    _, rz_bw = torso_profile(0.755)
    bow = add_empty("sl_bowtie", (0.0, 0.762, rz_bw + 0.056), col, parent)
    bow.rotation_euler = Euler((-0.24, 0.0, 0.0), "XYZ")
    add_sphere("sl_bow_knot", (0.0, 0.0, 0.012), 0.042, m["sailor_red"], segs=10, rings=8, col=col, parent=bow)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        add_sphere(f"sl_bow_loop_{side}", (sgn * 0.095, 0.010, 0.0), 0.072, m["sailor_red"],
                   segs=10, rings=8, scale=(1.22, 0.72, 0.48), col=col, parent=bow,
                   rot_xyz=(0.0, -sgn * 0.22, -sgn * 0.18))
        t_pts = [
            (sgn * 0.020, -0.015, 0.008),
            (sgn * 0.068, -0.075, 0.016),
            (sgn * 0.100, -0.135, 0.014),
        ]
        add_curved_tube(f"sl_bow_tail_{side}", t_pts, [0.026, 0.032, 0.014], m["sailor_red"], col, bow, segs=6)

    # 4. Crisp navy-blue casual sailor shorts + gleaming gold front waist buttons!
    add_clothing_shell(
        "sl_shorts", y_bot=0.22, y_top=0.455, mat=m["sailor_navy"], col=col, parent=parent,
        profile_fn=torso_profile, offset_top=0.046, offset_bot=0.052, flare_bot=0.012,
        segs=22, rings_n=5,
    )
    for sx, side in ((-0.20, "L"), (0.20, "R")):
        add_cyl(f"sl_short_leg_{side}", (sx, 0.250, 0.0), 0.146, 0.088, m["sailor_navy"],
                verts=14, radius_top=0.158, col=col, parent=parent)
    rx_sb, rz_sb = torso_profile(0.425)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        ang_b = sgn * 0.34
        add_sphere(f"sl_waist_btn_{side}",
                   (math.sin(ang_b) * (rx_sb + 0.056), 0.425, math.cos(ang_b) * (rz_sb + 0.056)),
                   0.024, m["gold"], segs=8, rings=6, scale=(1.0, 1.0, 0.45),
                   col=col, parent=parent, rot_xyz=(-0.10, ang_b, 0.0))


def build_police_peaked_cap(prefix, pos, m, col, parent, tilt_z=0.0):
    """Crisp navy SMC officer peaked cap sized snugly for the BIG spherical head."""
    cap = add_empty(f"{prefix}cap_grp", pos, col, parent)
    if tilt_z != 0.0:
        cap.rotation_euler = Euler((-0.06, -tilt_z, 0.0), "XYZ")
    else:
        cap.rotation_euler = Euler((-0.06, 0.0, 0.0), "XYZ")

    # Tapered flared navy officer crown sitting snugly on the spherical head top
    add_cyl(f"{prefix}cap_crown", (0.0, 0.17, 0.0), 0.435, 0.34, m["navy"],
            verts=24, radius_top=0.495, col=col, parent=cap)
    # Soft rounded top lip of officer cap
    add_torus(f"{prefix}cap_toprim", (0.0, 0.33, 0.0), 0.485, 0.036, m["navy"],
              major_seg=24, minor_seg=8, col=col, parent=cap)
    # Bright gold hatband
    add_torus(f"{prefix}cap_band", (0.0, 0.035, 0.0), 0.440, 0.028, m["gold"],
              major_seg=24, minor_seg=8, col=col, parent=cap)
    # Glossy tilted black curved officer visor brim
    add_sphere(f"{prefix}cap_visor", (0.0, -0.005, 0.33), 0.36, m["black"],
               segs=18, rings=10, scale=(1.10, 0.14, 0.74), col=col, parent=cap,
               rot_xyz=(0.24, 0, 0))
    # Gold & cyan SMC shield badge on front of cap
    add_sphere(f"{prefix}cap_shield", (0.0, 0.19, 0.470), 0.100, m["gold"],
               segs=14, rings=8, scale=(0.92, 1.16, 0.32), col=col, parent=cap)
    add_sphere(f"{prefix}cap_shield_in", (0.0, 0.19, 0.492), 0.056, m["mega_cyan"],
               segs=10, rings=6, scale=(0.88, 1.05, 0.25), col=col, parent=cap)
    return cap


def build_reporter_beret(prefix, pos, m, col, parent, beret_mat=None, band_mat=None):
    """Stylish jaunty honey-amber journalist beret tilted crisply above the forehead bangs
    with coordinated trim band, cute crown stem, and crisp sculpted white quill feather."""
    b_mat = beret_mat or m["amy_beret_amber"]
    tr_mat = band_mat or m["amy_beret_band"]
    hat = add_empty(f"{prefix}hat_grp", pos, col, parent)
    # Tilted jauntily back & slightly to the side so forehead & sleek bangs shine unobstructed!
    hat.rotation_euler = Euler((-0.16, 0.16, -0.14), "XYZ")

    # Plump, stylishly draped artist/journalist beret dome
    beret_prof = [
        (-0.03, 0.000, 0.000),
        (-0.01, 0.405, 0.398),
        (0.06, 0.545, 0.532),
        (0.15, 0.562, 0.548),
        (0.24, 0.475, 0.464),
        (0.30, 0.275, 0.270),
        (0.33, 0.000, 0.000),
    ]
    add_lathe_mesh(f"{prefix}beret_dome", beret_prof, b_mat, col, parent=hat, segs=24, subsurf=0)
    # Cute little beret center stem nub on top
    add_cyl(f"{prefix}beret_nub", (0.0, 0.345, 0.0), 0.028, 0.068, b_mat,
            verts=10, radius_top=0.018, col=col, parent=hat, rot_xyz=(0.16, 0, -0.14))
    # Crisp coordinated headband rim hugging cleanly around the beret base
    add_torus(f"{prefix}hat_band", (0.0, 0.002, 0.0), 0.415, 0.032, tr_mat,
              major_seg=24, minor_seg=8, col=col, parent=hat)
    # Crisp sculpted white quill feather tucked jauntily on the right side!
    q_pts = [
        (0.33, 0.03, 0.18),
        (0.45, 0.16, 0.14),
        (0.48, 0.34, 0.05),
        (0.40, 0.50, -0.04),
        (0.25, 0.62, -0.10),
    ]
    add_hair_strand(
        f"{prefix}feather", q_pts,
        half_ws=[0.012, 0.048, 0.078, 0.064, 0.008],
        half_ts=[0.010, 0.018, 0.020, 0.016, 0.006],
        mat=m["white"], col=col, parent=hat, center_ref=(0.0, 0.15, 0.0),
        tip_start=False, tip_end=True, subsurf=1,
    )
    # Delicate golden quill pin / clasp anchoring the feather cleanly into the hatband
    add_sphere(f"{prefix}feather_pin", (0.35, 0.04, 0.19), 0.030, m["gold"],
               segs=8, rings=6, col=col, parent=hat)
    return hat


def build_slr_camera(prefix, pos, m, col, parent, lens_mat=None):
    """Detailed vintage silver-and-black SLR camera with glossy cyan-blue lens & neat neck strap."""
    l_mat = lens_mat or m["lens_cyan"]
    cam = add_empty(f"{prefix}cam_grp", pos, col, parent)
    # Classic two-tone vintage SLR body: sleek black leatherette grip + brushed silver top deck!
    add_box(f"{prefix}cam_body", (0.0, -0.018, 0.0), (0.275, 0.145, 0.118), m["black"], col, cam, bevel=0.018)
    add_box(f"{prefix}cam_deck", (0.0, 0.064, 0.0), (0.272, 0.046, 0.116), m["silver"], col, cam, bevel=0.012)
    add_box(f"{prefix}cam_prism", (0.0, 0.102, -0.004), (0.118, 0.050, 0.088), m["silver"], col, cam, bevel=0.010)
    add_cyl(f"{prefix}cam_shutter", (0.095, 0.098, 0.012), 0.020, 0.026, m["silver"], verts=10, col=col, parent=cam)
    add_cyl(f"{prefix}cam_dial", (-0.092, 0.095, 0.008), 0.026, 0.022, m["black"], verts=10, col=col, parent=cam)
    # Silver lens barrel + black focus ring + glossy cyan-blue glass element!
    add_cyl(f"{prefix}cam_lens_o", (0.0, -0.010, 0.086), 0.078, 0.084, m["silver"],
            verts=16, col=col, parent=cam, rot_xyz=(math.pi * 0.5, 0, 0))
    add_torus(f"{prefix}cam_lens_ring", (0.0, -0.010, 0.095), 0.077, 0.012, m["black"],
              major_seg=16, minor_seg=6, col=col, parent=cam, rot_x=math.pi * 0.5)
    add_sphere(f"{prefix}cam_lens_glass", (0.0, -0.010, 0.124), 0.060, l_mat,
               segs=14, rings=8, scale=(1.0, 1.0, 0.36), col=col, parent=cam)
    # Subtle tiny white specular sparkle on the cyan lens!
    add_sphere(f"{prefix}cam_lens_glint", (-0.020, 0.012, 0.144), 0.013, m["eye_catch"],
               segs=8, rings=6, col=col, parent=cam)
    # Smooth slim black neck strap hugging gracefully around the collar
    strap_pts = [
        (-0.130, 0.068, -0.025),
        (-0.175, 0.145, -0.060),
        (-0.195, 0.215, -0.105),
        (-0.110, 0.252, -0.155),
        (0.000, 0.262, -0.172),
        (0.110, 0.252, -0.155),
        (0.195, 0.215, -0.105),
        (0.175, 0.145, -0.060),
        (0.130, 0.068, -0.025),
    ]
    add_curved_tube(f"{prefix}cam_strap", strap_pts, 0.013, m["black"], col, cam, segs=6, cap=False)
    return cam


def add_torso_sash(name, mat, col, parent, offset=0.058):
    """Analytically conforming diagonal white police sash joining cleanly into the waist belt (y=0.42)."""
    pts = []
    n = 9
    for i in range(n):
        t = i / (n - 1)
        y = 0.785 - 0.365 * t
        ang = math.radians(-54.0 + 114.0 * t)
        rx, rz = torso_profile(y)
        pts.append((math.sin(ang) * (rx + offset), y, math.cos(ang) * (rz + offset)))
    add_curved_tube(name, pts, 0.031, mat, col, parent, segs=8, cap=True)


def build_player_mole(pos, m, col):
    """Playable classic light sky-blue spherical-head Mole (ZERO cheek blushes!) + 7 everyday outfits."""
    root = add_empty("player_mole", pos, col)
    add_mole_base(root, "", m["mole_sky_blue"], m, col,
                  muzzle_mat=m["mole_muzzle_cream"], belly_mat=m["mole_muzzle_cream"],
                  foot_mat=m["shoe_blue"], expression="happy",
                  cheek_blush=False, sneaker_toecap=True)

    # --- Outfit 1 (Default): 经典摩尔背带裤装 ---
    o1 = add_empty("outfit_overalls", (0, 0, 0), col, root)
    build_outfit_overalls(o1, m, col)

    # --- Outfit 2: 清爽学生套装 (#183) ---
    o2 = add_empty("outfit_student", (0, 0, 0), col, root)
    build_outfit_student(o2, m, col)

    # --- Outfit 3: 摩乐乐元气马甲装 ---
    o3 = add_empty("outfit_molele", (0, 0, 0), col, root)
    build_outfit_molele(o3, m, col)

    # --- Outfit 4: 夏日郊游套装 (#334) ---
    o4 = add_empty("outfit_summer", (0, 0, 0), col, root)
    build_outfit_summer(o4, m, col)

    # --- Outfit 5 (v4 NEW): 小黄鸭雨衣套装 ---
    o5 = add_empty("outfit_raincoat", (0, 0, 0), col, root)
    build_outfit_raincoat(o5, m, col)

    # --- Outfit 6 (v4 NEW): 奶白草莓卫衣休闲装 ---
    o6 = add_empty("outfit_hoodie", (0, 0, 0), col, root)
    build_outfit_hoodie(o6, m, col)

    # --- Outfit 7 (v4 NEW): 经典蓝白海魂衫水手装 ---
    o7 = add_empty("outfit_sailor", (0, 0, 0), col, root)
    build_outfit_sailor(o7, m, col)
    return root


# ---------------------------------------------------------------------------
# 5 Classic Mole's World NPCs (All Fitted to BIG Spherical Head!)
# ---------------------------------------------------------------------------
def build_npc_claw(pos, m, col):
    """克劳神父: White spherical-head Mole, tall white-and-gold bishop mitre with 'M',
    white ceremonial robe + crimson stole with double gold crosses, prayer book,
    red cross wooden staff, and floating golden 3-leaf Super Lamu (claw_lamu)."""
    root = add_empty("npc_claw", pos, col)
    head, _, _ = add_mole_base(
        root, "claw_", m["mole_white"], m, col,
        muzzle_mat=m["mole_muzzle_peach"], show_belly=False,
        foot_mat=m["brown"], expression="happy",
        arm_pose_l=(0.48, 0.0, -0.06), arm_pose_r=(0.48, 0.0, 0.06),
    )

    # White ceremonial bishop robe + gold hem + collar in neck crease
    add_clothing_shell("claw_robe", y_bot=0.17, y_top=0.80, mat=m["white"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.036, offset_bot=0.054, flare_bot=0.095)
    add_torus("claw_collar", (0.0, 0.800, 0.0), 0.342, 0.044, m["white"],
              major_seg=22, minor_seg=8, col=col, parent=root)
    add_torus("claw_collar_gold", (0.0, 0.772, 0.0), 0.362, 0.014, m["gold"],
              major_seg=22, minor_seg=6, col=col, parent=root)
    add_torus("claw_hem_gold", (0.0, 0.18, 0.0), 0.375, 0.024, m["gold"],
              major_seg=22, minor_seg=6, col=col, parent=root)

    # Crimson front stole curving cleanly over flared white robe + double golden crosses!
    def claw_robe_surface(y):
        rx, rz = torso_profile(y)
        t_r = max(0.0, min(1.0, (y - 0.17) / (0.81 - 0.17)))
        off_r = 0.054 + (0.036 - 0.054) * t_r + 0.095 * ((1.0 - t_r) ** 1.55)
        return (rx + off_r, rz + off_r)

    add_surface_patch(
        "claw_stole_blush", claw_robe_surface,
        y_center=0.49, y_half=0.27, ang_half=0.26,
        offset=0.014, mat=m["crimson"], col=col, parent=root,
        y_clamp=(0.20, 0.78), n_rad=3, n_ang=18, edge_off=0.007, subsurf=1,
    )
    for cy in (0.62, 0.40):
        _, rz_r = claw_robe_surface(cy)
        add_cross_3d(f"claw_stole_x_{cy}", (0.0, cy, rz_r + 0.025), 0.135, m["gold"], col, root)

    # Tall white-and-gold bishop mitre seated cleanly on top of the BIG spherical head (parented to head!)
    # Local head coordinates (head_group is at y=1.24; top of head is local y=+0.49)
    mitre_prof = [
        (0.28, 0.455, 0.440),
        (0.42, 0.485, 0.435),
        (0.68, 0.410, 0.335),
        (0.95, 0.245, 0.180),
        (1.10, 0.000, 0.000),
    ]
    add_lathe_mesh("claw_mitre", mitre_prof, m["white"], col, parent=head, segs=24, subsurf=0)
    add_torus("claw_mitre_rim", (0.0, 0.31, 0.0), 0.462, 0.044, m["gold"],
              major_seg=24, minor_seg=8, col=col, parent=head)
    band_pts = [(0.0, 0.34, 0.455), (0.0, 0.58, 0.398), (0.0, 0.85, 0.268), (0.0, 1.07, 0.045)]
    add_curved_tube("claw_mitre_vband", band_pts, 0.042, m["gold"], col, head, segs=8)
    add_sculpted_letter_M("claw_mitre_M_bg", (0.0, 0.48, 0.448), 0.195, m["crimson"], col, head)
    add_sculpted_letter_M("claw_mitre_M", (0.0, 0.48, 0.465), 0.165, m["gold"], col, head)

    # Open prayer book held cleanly in right hand (viewer's left)
    book = add_empty("claw_book", (-0.49, 0.52, 0.26), col, root)
    book.rotation_euler = Euler((0.46, 0.16, 0.32), "XYZ")
    add_box("claw_book_l", (-0.105, 0.0, 0.0), (0.19, 0.03, 0.23), m["crimson"], col, book, rot_xyz=(0, 0, -0.22))
    add_box("claw_book_r", (0.105, 0.0, 0.0), (0.19, 0.03, 0.23), m["crimson"], col, book, rot_xyz=(0, 0, 0.22))
    add_box("claw_page_l", (-0.095, 0.025, 0.0), (0.17, 0.025, 0.20), m["cream"], col, book, rot_xyz=(0, 0, -0.22))
    add_box("claw_page_r", (0.095, 0.025, 0.0), (0.17, 0.025, 0.20), m["cream"], col, book, rot_xyz=(0, 0, 0.22))

    # Tall wooden staff with bold crimson cross in left hand (viewer's right)
    add_cyl("claw_staff", (0.58, 1.08, 0.20), 0.044, 2.12, m["wood"], verts=10, col=col, parent=root)
    add_cross_3d("claw_staff_x", (0.58, 2.22, 0.20), 0.48, m["crimson"], col, root)

    # Golden 3-leaf Super Lamu hovering beside Father Claw (kept as child claw_lamu for world.js!)
    add_lamu_pet("claw_lamu", (-0.95, 1.38, 0.12), m, col, parent=root, scale=0.84,
                 super_lamu=True, leaf_pivot_prefix="claw_lamu_")
    return root


def build_npc_aier(pos, m, col):
    """艾尔警官: Warm amber spherical-head Mole, furrowed determined brows, crisp navy
    peaked officer cap + SMC badge, navy uniform with white diagonal sash & gold badge."""
    root = add_empty("npc_aier", pos, col)
    head, _, _ = add_mole_base(
        root, "aier_", m["mole_amber"], m, col,
        muzzle_mat=m["mole_cream"], show_belly=False,
        foot_mat=m["navy"], expression="determined",
    )

    add_clothing_shell("aier_coat", y_bot=0.22, y_top=0.81, mat=m["navy"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.036, offset_bot=0.048, flare_bot=0.04)
    add_torus("aier_collar", (0.0, 0.815, 0.0), 0.338, 0.040, m["navy"],
              major_seg=22, minor_seg=8, col=col, parent=root)
    add_torso_sash("aier_sash", m["white"], col, root, offset=0.058)
    rx_w, rz_w = torso_profile(0.42)
    add_torus("aier_belt", (0.0, 0.42, 0.0), rx_w + 0.038, 0.030, m["white"],
              major_seg=24, minor_seg=8, col=col, parent=root)
    add_box("aier_buckle", (0.0, 0.42, rz_w + 0.058), (0.115, 0.095, 0.048), m["silver"], col, root, bevel=0.014)
    rx_b, rz_b = torso_profile(0.64)
    add_sphere("aier_badge", (0.18, 0.64, rz_b + 0.022), 0.066, m["gold"],
               segs=10, rings=8, scale=(0.90, 1.12, 0.35), col=col, parent=root, rot_xyz=(0, 0.42, 0))
    for sx in (-0.34, 0.34):
        add_box(f"aier_ep_{sx}", (sx, 0.785, 0.0), (0.145, 0.045, 0.145), m["gold"], col, root, bevel=0.014)
    for by in (0.54, 0.66):
        _, rz_bt = torso_profile(by)
        add_sphere(f"aier_btn_{by}", (-0.12, by, rz_bt + 0.034), 0.022, m["gold"], segs=8, rings=6, col=col, parent=root)

    # Navy peaked officer cap seated cleanly on the spherical head (jauntily tilted)
    build_police_peaked_cap("aier_", (0.0, 0.36, -0.02), m, col, head, tilt_z=0.08)
    return root


def build_npc_amy(pos, m, col):
    """艾米记者 (v4 Beautified!): Soft pastel rose-pink spherical-head Mole (ZERO cheek blushes!),
    larger sparkling dark eyes w/ delicate outward lashes & happy open smile, sleek curved
    warm plum-brown swept-side bangs sitting cleanly HIGH on her forehead (zero eye overlap!) +
    cute tapered side hair curls, jaunty tilted honey-amber beret w/ crisp white quill feather,
    sunny butter-yellow collared shirt w/ white collar lapels, cropped slate-navy press vest w/
    gold pocket buttons, detailed vintage silver-black camera w/ cyan lens, & red-white sneakers!"""
    root = add_empty("npc_amy", pos, col)
    head, _, _ = add_mole_base(
        root, "amy_", m["amy_fur_pink"], m, col,
        muzzle_mat=m["mole_cream"], show_belly=False,
        foot_mat=m["crimson"], expression="open_smile_lashes",
        arm_pose_r=(0.24, 0.0, -0.34), cheek_blush=False,
        sneaker_toecap=True, eye_scale=1.12,
    )

    # 1. Sleek, continuous back & side bob hair shell hugging the spherical head smoothly up into the beret
    #    (no bulky front forehead dome — leaves front forehead bright & open for delicate swept bangs!)
    add_clothing_shell(
        "amy_hair_back", y_bot=-0.20, y_top=0.43, mat=m["amy_hair_plum"], col=col, parent=head,
        profile_fn=head_profile_local, offset_top=0.022, offset_bot=0.040, flare_bot=0.020,
        segs=24, rings_n=9, open_front_ang=math.radians(74.0), thickness=0.024, subsurf=0,
    )
    # Soft rounded lower bob hem rim curving gracefully around the back of the head
    hb_pts = []
    rx_hb, rz_hb = head_profile_local(-0.20)
    for i in range(13):
        a = math.radians(74.0) + (2.0 * math.pi - 2.0 * math.radians(74.0)) * i / 12.0
        hb_pts.append((math.sin(a) * (rx_hb + 0.048), -0.205, math.cos(a) * (rz_hb + 0.048)))
    add_curved_tube("amy_hair_hem", hb_pts, 0.024, m["amy_hair_plum"], col, head, segs=8)

    # Compact upper-back hair cap tucked cleanly inside the beret (never bulges onto forehead!)
    add_sphere("amy_hair_crown", (0.0, 0.30, -0.065), 0.445, m["amy_hair_plum"],
               segs=20, rings=10, scale=(1.01, 0.50, 0.94), col=col, parent=head)

    # 2. Delicate, sleek, curved SWEPT-SIDE BANGS sitting cleanly HIGH on her upper forehead
    #    (local y=+0.26..+0.42, well above her sparkling eyes at y=+0.115..+0.212 with cute asymmetric part!)
    def hpt(ang, dy, off=0.018):
        rx_h, rz_h = head_profile_local(dy)
        return (math.sin(ang) * (rx_h + off), dy, math.cos(ang) * (rz_h + off))

    # Main graceful diagonal swept-right bang sweeping smoothly from cute left-side part to right temple
    bang_r1 = [
        hpt(-0.34, 0.405, 0.010),
        hpt(-0.10, 0.365, 0.024),
        hpt(0.18, 0.320, 0.026),
        hpt(0.50, 0.275, 0.026),
        hpt(0.84, 0.220, 0.024),
        hpt(1.16, 0.145, 0.020),
    ]
    add_hair_strand(
        "amy_bang_sweep_R1", bang_r1,
        half_ws=[0.012, 0.064, 0.072, 0.068, 0.056, 0.010],
        half_ts=[0.008, 0.024, 0.026, 0.025, 0.022, 0.008],
        mat=m["amy_hair_plum"], col=col, parent=head, subsurf=1,
    )
    # Soft feathered lower-right wisp accent tucked just beneath the main sweep for charming volume
    bang_r2 = [
        hpt(0.08, 0.365, 0.012),
        hpt(0.32, 0.322, 0.022),
        hpt(0.62, 0.268, 0.024),
        hpt(0.92, 0.195, 0.022),
        hpt(1.18, 0.105, 0.014),
    ]
    add_hair_strand(
        "amy_bang_sweep_R2", bang_r2,
        half_ws=[0.010, 0.048, 0.052, 0.044, 0.008],
        half_ts=[0.008, 0.020, 0.022, 0.018, 0.006],
        mat=m["amy_hair_plum"], col=col, parent=head, subsurf=1,
    )
    # Cute shorter swept-left forehead bang framing the left side of her cute asymmetric part!
    bang_l1 = [
        hpt(-0.32, 0.405, 0.010),
        hpt(-0.54, 0.352, 0.024),
        hpt(-0.78, 0.285, 0.026),
        hpt(-1.02, 0.205, 0.024),
        hpt(-1.22, 0.115, 0.016),
    ]
    add_hair_strand(
        "amy_bang_sweep_L", bang_l1,
        half_ws=[0.012, 0.058, 0.062, 0.050, 0.010],
        half_ts=[0.008, 0.023, 0.025, 0.022, 0.008],
        mat=m["amy_hair_plum"], col=col, parent=head, subsurf=1,
    )

    # 3. Two adorable tapered curved side hair curls hugging the left & right cheeks cleanly (x ≈ ±0.50)!
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        curl_pts = [
            (sgn * 0.47, 0.24, 0.12),
            (sgn * 0.530, 0.09, 0.15),
            (sgn * 0.535, -0.06, 0.17),
            (sgn * 0.495, -0.17, 0.21),
            (sgn * 0.425, -0.23, 0.25),
        ]
        add_hair_strand(
            f"amy_side_curl_{side}", curl_pts,
            half_ws=[0.018, 0.058, 0.062, 0.048, 0.010],
            half_ts=[0.012, 0.028, 0.030, 0.024, 0.008],
            mat=m["amy_hair_plum"], col=col, parent=head, subsurf=1,
        )

    # 4. Bright sunny butter-yellow collared shirt + neat white collar lapels + short sleeves!
    add_clothing_shell("amy_shirt", y_bot=0.35, y_top=0.81, mat=m["amy_shirt_butter"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.028, offset_bot=0.036, segs=20, rings_n=6)
    add_torus("amy_collar_ring", (0.0, 0.812, 0.0), 0.330, 0.030, m["white"],
              major_seg=20, minor_seg=6, col=col, parent=root)
    add_short_sleeve_cap("amy_", m["amy_shirt_butter"], col, root)
    # Crisp sculpted white folded collar lapels framing the front neckline!
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        add_sphere(f"amy_collar_lapel_{side}", (sgn * 0.115, 0.772, 0.318), 0.072, m["white"],
                   segs=10, rings=8, scale=(1.22, 0.54, 0.42), col=col, parent=root,
                   rot_xyz=(0.38, sgn * 0.30, -sgn * 0.28))

    # 5. Tailored cropped slate-navy press vest + golden pocket buttons + matching slate shorts!
    add_clothing_shell("amy_vest", y_bot=0.36, y_top=0.79, mat=m["amy_vest_slate"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.048, offset_bot=0.056,
                       open_front_ang=math.radians(28.0), thickness=0.022, segs=20, rings_n=6)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        ang_p = sgn * 0.56
        rx_p, rz_p = torso_profile(0.455)
        px = math.sin(ang_p) * (rx_p + 0.060)
        pz = math.cos(ang_p) * (rz_p + 0.060)
        add_box(f"amy_pkt_{side}", (px, 0.455, pz), (0.130, 0.100, 0.032),
                m["amy_vest_slate"], col, root, rot_xyz=(-0.08, ang_p, 0.0), bevel=0.010)
        # Golden pocket button accent on each vest pocket!
        add_sphere(f"amy_pkt_btn_{side}", (px * 1.03, 0.482, pz * 1.03), 0.022, m["gold"],
                   segs=8, rings=6, scale=(1.0, 1.0, 0.46), col=col, parent=root,
                   rot_xyz=(-0.08, ang_p, 0.0))

    # Cute tailored slate-navy reporter shorts below the cropped vest
    add_clothing_shell("amy_shorts", y_bot=0.22, y_top=0.38, mat=m["amy_vest_slate"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.044, offset_bot=0.052, flare_bot=0.012,
                       segs=20, rings_n=4)
    for sx, side in ((-0.20, "L"), (0.20, "R")):
        add_cyl(f"amy_short_leg_{side}", (sx, 0.250, 0.0), 0.146, 0.088, m["amy_vest_slate"],
                verts=14, radius_top=0.158, col=col, parent=root)

    # 6. Detailed vintage silver-and-black SLR camera w/ glossy cyan-blue lens + jaunty honey beret!
    build_slr_camera("amy_", (0.0, 0.565, 0.468), m, col, root, lens_mat=m["lens_cyan"])
    # Seat honey-amber beret snugly right above the sleek swept bangs for adorable chic proportions!
    build_reporter_beret("amy_", (0.04, 0.345, -0.045), m, col, head,
                         beret_mat=m["amy_beret_amber"], band_mat=m["amy_beret_band"])
    return root


def build_npc_tutu(pos, m, col):
    """兔兔主编: Peach/cream spherical-head Mole, warm orange sculpted bob hair framing BOTH
    round cheeks + white headband + tall pink-lined rabbit ears, cute teal editor pinafore/apron
    over white collared shirt, arms curved gently forward holding the emerald green notebook."""
    root = add_empty("npc_tutu", pos, col)
    head, _, _ = add_mole_base(
        root, "tutu_", m["mole_peach"], m, col,
        muzzle_mat=m["mole_peach"], show_belly=False,
        foot_mat=m["tutu_teal"], expression="lashes",
        arm_pose_l=(0.52, 0.30, -0.10), arm_pose_r=(0.52, -0.30, 0.10),
    )

    # Warm orange sculpted bob hair framing both round spherical cheeks!
    # Built as a smooth closed spherical-conforming helmet bob parented to head_group
    add_clothing_shell(
        "tutu_hair_bob", y_bot=-0.34, y_top=0.38, mat=m["hair_orange"], col=col, parent=head,
        profile_fn=head_profile_local, offset_top=0.036, offset_bot=0.064, flare_bot=0.068,
        segs=22, rings_n=9, open_front_ang=math.radians(56.0), thickness=0.038, subsurf=0,
    )
    # Smooth orange hair crown dome covering top of spherical head
    add_sphere("tutu_hair_crown", (0.0, 0.25, -0.015), 0.505, m["hair_orange"],
               segs=22, rings=12, scale=(1.06, 0.62, 1.04), col=col, parent=head)
    # Lush curved orange forehead bangs framing the brow cleanly above the eyes
    bang_specs = [
        (-0.30, 0.275, 0.37, 0.125, 0.26),
        (-0.15, 0.305, 0.43, 0.120, 0.12),
        (0.00, 0.312, 0.45, 0.120, 0.00),
        (0.15, 0.305, 0.43, 0.120, -0.12),
        (0.30, 0.275, 0.37, 0.125, -0.26),
    ]
    for i, (bx, by, bz, br, rz) in enumerate(bang_specs):
        add_sphere(f"tutu_bang_{i}", (bx, by, bz), br, m["hair_orange"],
                   segs=12, rings=8, scale=(1.10, 1.15, 0.48), col=col, parent=head,
                   rot_xyz=(-0.35, bx * 0.85, rz))

    # Plush white curved headband hugging over the top of the orange bob
    hb_pts = []
    for i in range(13):
        a = math.radians(-82.0 + 164.0 * i / 12.0)
        hb_pts.append((math.sin(a) * 0.545, 0.02 + math.cos(a) * 0.545, 0.02))
    add_curved_tube("tutu_headband", hb_pts, 0.042, m["white"], col, head, segs=10, cap=True)

    # Tall sculpted plush rabbit ears with lavender-pink inner lining (right playfully tilted!)
    add_sphere("tutu_ear_L", (-0.25, 0.90, 0.02), 0.155, m["white"],
               segs=16, rings=10, scale=(0.68, 2.38, 0.44), col=col, parent=head,
               rot_xyz=(0.06, 0, 0.20))
    add_sphere("tutu_earin_L", (-0.24, 0.88, 0.072), 0.098, m["ear_pink"],
               segs=12, rings=8, scale=(0.55, 2.08, 0.26), col=col, parent=head,
               rot_xyz=(0.06, 0, 0.20))

    add_sphere("tutu_ear_R", (0.31, 0.83, 0.02), 0.155, m["white"],
               segs=16, rings=10, scale=(0.68, 2.28, 0.44), col=col, parent=head,
               rot_xyz=(0.08, 0, -0.58))
    add_sphere("tutu_earin_R", (0.30, 0.81, 0.072), 0.098, m["ear_pink"],
               segs=12, rings=8, scale=(0.55, 1.98, 0.26), col=col, parent=head,
               rot_xyz=(0.08, 0, -0.58))

    # White collared shirt + cute teal editor pinafore/apron
    add_clothing_shell("tutu_blouse", y_bot=0.58, y_top=0.81, mat=m["white"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.028, offset_bot=0.032)
    add_torus("tutu_collar", (0.0, 0.81, 0.0), 0.330, 0.034, m["white"],
              major_seg=22, minor_seg=6, col=col, parent=root)
    # Cute white Peter Pan collar flaps on front chest
    for sx, sgn in ((-0.12, -1.0), (0.12, 1.0)):
        add_sphere(f"tutu_collar_flap_{sx}", (sx, 0.77, 0.32), 0.075, m["white"],
                   segs=10, rings=8, scale=(1.25, 0.55, 0.45), col=col, parent=root,
                   rot_xyz=(0.35, sgn * 0.30, -sgn * 0.25))

    add_clothing_shell("tutu_dress", y_bot=0.20, y_top=0.69, mat=m["tutu_teal"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.044, offset_bot=0.062, flare_bot=0.105)
    # Teal pinafore shoulder straps curving snugly over torso
    for sx in (-0.17, 0.17):
        strap_pts = [
            (sx, 0.66, 0.38),
            (sx * 1.06, 0.78, 0.26),
            (sx * 1.06, 0.81, 0.02),
            (sx, 0.77, -0.26),
            (sx, 0.66, -0.36),
        ]
        add_curved_tube(f"tutu_strap_{sx}", strap_pts, 0.028, m["tutu_teal"], col, root, segs=8)

    # Emerald green hardcover notebook held cleanly in front of pinafore (zero dress clipping!)
    nb = add_empty("tutu_notebook", (0.0, 0.50, 0.55), col, root)
    nb.rotation_euler = Euler((0.15, 0.0, 0.0), "XYZ")
    add_box("tutu_nb_cov", (0.0, 0.0, 0.0), (0.31, 0.35, 0.060), m["book_emerald"], col, nb, bevel=0.015)
    add_box("tutu_nb_pg", (0.018, 0.0, 0.0), (0.28, 0.31, 0.040), m["cream"], col, nb)
    return root


def build_npc_jessie(pos, m, col):
    """杰西向导: Golden-amber spherical-head Mole, HUGE iconic spotted yellow mushroom hat
    with sky-blue spots & 3D purple '?' sitting snugly on the spherical head, lime guide tunic
    + gold SMC pin + holding cyan megaphone."""
    root = add_empty("npc_jessie", pos, col)
    head, _, _ = add_mole_base(
        root, "jessie_", m["mole_gold_fur"], m, col,
        muzzle_mat=m["mole_cream"], show_belly=False,
        foot_mat=m["crimson"], expression="open_smile",
        arm_pose_r=(0.52, 0.0, -0.32),
    )

    # Lime-green SMC guide tunic + dark-green collar trim + golden SMC pin
    add_clothing_shell("jessie_vest", y_bot=0.24, y_top=0.81, mat=m["guide_lime"], col=col, parent=root,
                       profile_fn=torso_profile, offset_top=0.036, offset_bot=0.048, flare_bot=0.035)
    add_torus("jessie_collar", (0.0, 0.815, 0.0), 0.338, 0.038, m["guide_dark"],
              major_seg=22, minor_seg=8, col=col, parent=root)
    _, rz_j = torso_profile(0.64)
    add_sphere("jessie_badge", (-0.18, 0.64, rz_j + 0.025), 0.072, m["gold"],
               segs=10, rings=8, scale=(0.95, 1.15, 0.35), col=col, parent=root, rot_xyz=(0, -0.40, 0))

    # HUGE ICONIC spotted yellow mushroom hat seated snugly on the BIG spherical head!
    # Parented to head_group (local y=+0.26 is world y=1.50; head crown is local y=+0.49)
    mush_prof = [
        (0.24, 0.445, 0.425),
        (0.28, 0.720, 0.680),  # wide plump mushroom brim
        (0.42, 0.745, 0.705),
        (0.60, 0.640, 0.605),
        (0.76, 0.435, 0.415),
        (0.86, 0.220, 0.210),
        (0.90, 0.000, 0.000),
    ]
    add_lathe_mesh("jessie_mush_cap", mush_prof, m["mush_yellow"], col, parent=head, segs=26, subsurf=0)

    # Flush sky-blue circular spots oriented smoothly along the mushroom dome curvature!
    spot_specs = [
        (-0.54, 0.46, 0.39, 0.140, (0.28, -0.92, 0.24)),
        (0.54, 0.46, 0.39, 0.140, (0.28, 0.92, -0.24)),
        (-0.48, 0.64, -0.32, 0.132, (-0.36, -2.15, 0.25)),
        (0.48, 0.64, -0.32, 0.132, (-0.36, 2.15, -0.25)),
        (0.00, 0.50, -0.64, 0.155, (-0.28, math.pi, 0.0)),
        (0.00, 0.855, 0.00, 0.135, (math.pi * 0.5, 0.0, 0.0)),
    ]
    for i, (sx, sy, sz, sr, rot_s) in enumerate(spot_specs):
        add_sphere(f"jessie_spot_{i}", (sx, sy, sz), sr, m["mush_spot"],
                   segs=14, rings=8, scale=(1.0, 1.0, 0.35), col=col, parent=head, rot_xyz=rot_s)

    # Bold 3D sculpted purple '?' right on the front of the yellow mushroom cap!
    add_sculpted_qmark("jessie_qmark", (0.0, 0.54, 0.675), 0.34, m["qmark_purple"],
                       col, head, rot_xyz=(-0.28, 0, 0))

    # Bright cyan-and-white megaphone held cleanly in left hand (viewer's right)
    mega = add_empty("jessie_megaphone", (0.56, 0.70, 0.28), col, root)
    mega.rotation_euler = Euler((0.18, 0.0, -0.32), "XYZ")
    add_cyl("jessie_mega_cone", (0.0, 0.0, 0.14), 0.058, 0.34, m["mega_cyan"],
            verts=18, radius_top=0.175, col=col, parent=mega, rot_xyz=(math.pi * 0.5, 0, 0))
    add_torus("jessie_mega_rim", (0.0, 0.0, 0.31), 0.175, 0.022, m["white"],
              major_seg=20, minor_seg=6, col=col, parent=mega, rot_x=math.pi * 0.5)
    add_cyl("jessie_mega_hdl", (0.0, -0.10, 0.04), 0.026, 0.16, m["white"], verts=8, col=col, parent=mega)
    return root


# ---------------------------------------------------------------------------
# Visibility & Preview Duplication Helpers
# ---------------------------------------------------------------------------
def set_hide_recursive(obj, hidden):
    if not obj:
        return
    obj.hide_render = hidden
    obj.hide_viewport = hidden
    for ch in obj.children:
        set_hide_recursive(ch, hidden)


def duplicate_hierarchy(src_obj, col, name_prefix="prev_", pos=(0, 0, 0), rot_y=0.0):
    """Create a render-only linked duplicate hierarchy in a temporary preview collection."""
    def _dup(o, parent_new):
        o_new = o.copy()
        o_new.name = f"{name_prefix}{o.name}"
        link_obj(o_new, col)
        o_new.parent = parent_new
        if parent_new is not None:
            o_new.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for ch in o.children:
            _dup(ch, o_new)
        return o_new

    dup_root = _dup(src_obj, None)
    dup_root.location = t2b(*pos)
    dup_root.rotation_euler = Euler((0.0, 0.0, rot_y), "XYZ")
    return dup_root


def remove_collection_recursive(col):
    if not col:
        return
    for obj in list(col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(col)


PLAYER_OUTFITS = (
    "outfit_overalls",
    "outfit_student",
    "outfit_molele",
    "outfit_summer",
    "outfit_raincoat",
    "outfit_hoodie",
    "outfit_sailor",
)


def hide_outfit_in_tree(root, visible_suffix):
    """Within a duplicated or real player_mole tree, show only visible_suffix (or None for bare)."""
    for ch in root.children:
        for oid in PLAYER_OUTFITS:
            if ch.name.endswith(oid):
                set_hide_recursive(ch, visible_suffix != oid)


def verify_glb_contract(glb_path):
    """Verify exported GLB size & required Three.js node contract right after export."""
    import json
    import struct

    size_bytes = os.path.getsize(glb_path)
    with open(glb_path, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        chunk_len, chunk_type = struct.unpack("<I4s", f.read(8))
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))

    nodes = gltf.get("nodes", [])
    node_names = {n.get("name", "") for n in nodes}
    scene_roots = [nodes[idx].get("name", "") for idx in gltf["scenes"][0].get("nodes", [])]

    required_roots = {"player_mole", "lamu_pet", "npc_claw", "npc_aier", "npc_amy", "npc_tutu", "npc_jessie"}
    required_nodes = required_roots | {
        "head_group", "limb_arm_L", "limb_arm_R", "limb_leg_L", "limb_leg_R",
        "outfit_overalls", "outfit_student", "outfit_molele", "outfit_summer",
        "outfit_raincoat", "outfit_hoodie", "outfit_sailor",
        "lamu_leaf_L", "lamu_leaf_R", "claw_lamu",
    }
    missing = sorted(required_nodes - node_names)
    missing_roots = sorted(required_roots - set(scene_roots))

    # Verify zero Mole cheek_L/cheek_R nodes exist (only Lamu cheeks allowed!)
    mole_cheeks = sorted(
        n for n in node_names
        if ("cheek_L" in n or "cheek_R" in n)
    )

    print(f"[GLB VERIFY] file={glb_path} size={size_bytes} bytes ({size_bytes/1024:.1f} KB / {size_bytes/(1024*1024):.2f} MB)")
    print(f"[GLB VERIFY] top-level roots={sorted(scene_roots)}")
    if missing:
        raise RuntimeError(f"Missing required GLB nodes: {missing}")
    if missing_roots:
        raise RuntimeError(f"Missing top-level GLB roots: {missing_roots}")
    if mole_cheeks:
        raise RuntimeError(f"Unexpected Mole cheek blush nodes found: {mole_cheeks}")
    if size_bytes > int(2.7 * 1024 * 1024):
        raise RuntimeError(f"GLB size {size_bytes/(1024*1024):.2f} MB exceeds 2.7 MB budget!")
    print("[GLB VERIFY] ALL required rig nodes, 7 casual outfits, zero Mole cheek blushes & size budget verified OK!")


def main():
    clear_scene()
    col = get_or_create_collection("Characters")
    m = make_char_mats()

    # Build all 7 top-level character roots cleanly
    player = build_player_mole((0.0, 0.0, 0.0), m, col)
    # Detached top-level lamu_pet sibling (bottom at local y=0.0!)
    lamu = add_lamu_pet("lamu_pet", (0.0, 0.0, 0.0), m, col, parent=None,
                        scale=1.0, super_lamu=False, leaf_pivot_prefix="lamu_")

    claw = build_npc_claw((0.0, 0.0, 0.0), m, col)
    aier = build_npc_aier((0.0, 0.0, 0.0), m, col)
    amy = build_npc_amy((0.0, 0.0, 0.0), m, col)
    tutu = build_npc_tutu((0.0, 0.0, 0.0), m, col)
    jessie = build_npc_jessie((0.0, 0.0, 0.0), m, col)

    # Studio floor & bright Pixar-style 3-point lighting for renders
    studio_col = get_or_create_collection("StudioStage")
    add_box("showcase_floor", (0, -0.05, 4.0), (52, 0.1, 32), m["studio_floor"], studio_col)
    setup_world_sky((0.92, 0.96, 1.0), strength=0.66)
    add_sun("KeySun", energy=2.3, color=(1.0, 0.96, 0.90), rot_deg=(46, 0, -24), col=studio_col)
    add_area_light("FillLight", (-4.5, 3.8, 7.5), (0, 1.0, 0), energy=180.0, color=(0.94, 0.97, 1.0), size=9.0, col=studio_col)
    add_area_light("RimLight", (3.5, 4.5, -5.5), (0, 1.2, 0), energy=200.0, color=(1.0, 0.95, 0.88), size=9.0, col=studio_col)

    all_main = (player, lamu, claw, aier, amy, tutu, jessie)

    # -----------------------------------------------------------------------
    # RENDER 1: mole_v4_turnaround.png (4 views of sky-blue Mole — NO cheek blush! — in outfit_overalls)
    # -----------------------------------------------------------------------
    for obj in all_main:
        set_hide_recursive(obj, True)

    turn_col = get_or_create_collection("PreviewTurnaround")
    set_hide_recursive(player, False)
    set_hide_recursive(lamu, False)

    t_front = duplicate_hierarchy(player, turn_col, "t1_", pos=(-3.15, 0.0, 0.0), rot_y=0.0)
    hide_outfit_in_tree(t_front, "outfit_overalls")

    t_34 = duplicate_hierarchy(player, turn_col, "t2_", pos=(-1.25, 0.0, 0.0), rot_y=0.42)
    hide_outfit_in_tree(t_34, "outfit_overalls")
    duplicate_hierarchy(lamu, turn_col, "t2l_", pos=(-0.22, 0.0, 0.28), rot_y=-0.20)

    t_side = duplicate_hierarchy(player, turn_col, "t3_", pos=(1.25, 0.0, 0.0), rot_y=math.pi * 0.5)
    hide_outfit_in_tree(t_side, "outfit_overalls")

    t_back = duplicate_hierarchy(player, turn_col, "t4_", pos=(3.05, 0.0, 0.0), rot_y=math.pi)
    hide_outfit_in_tree(t_back, "outfit_overalls")

    set_hide_recursive(player, True)
    set_hide_recursive(lamu, True)

    setup_cycles_render(1600, 560, samples=32)
    cam_turn = add_camera("CamTurnaround", (0.0, 1.50, 9.6), (0.0, 0.92, 0.0), lens=42.0, col=studio_col)
    bpy.context.scene.camera = cam_turn
    render_to("mole_v4_turnaround.png")
    remove_collection_recursive(turn_col)

    # -----------------------------------------------------------------------
    # RENDER 2: amy_v4_closeup.png (Dedicated Front + 3/4 + Side-Back closeup of redesigned Amy!)
    # -----------------------------------------------------------------------
    amy_col = get_or_create_collection("PreviewAmyCloseup")
    set_hide_recursive(amy, False)
    duplicate_hierarchy(amy, amy_col, "amy_f_", pos=(-1.45, 0.0, 0.0), rot_y=0.0)
    duplicate_hierarchy(amy, amy_col, "amy_q_", pos=(0.05, 0.0, 0.0), rot_y=0.52)
    duplicate_hierarchy(amy, amy_col, "amy_b_", pos=(1.55, 0.0, 0.0), rot_y=-2.45)
    set_hide_recursive(amy, True)

    setup_cycles_render(1500, 720, samples=36)
    cam_amy = add_camera("CamAmyCloseup", (0.05, 1.62, 6.8), (0.05, 1.08, 0.0), lens=46.0, col=studio_col)
    bpy.context.scene.camera = cam_amy
    render_to("amy_v4_closeup.png")
    remove_collection_recursive(amy_col)

    # -----------------------------------------------------------------------
    # RENDER 3: characters_v4_showcase.png
    #   2-Row Studio Showcase:
    #     Front Row: ALL 7 Everyday Outfits on Light Sky-Blue player_mole (+ lamu_pet)
    #     Upper Riser Row: ALL 5 Classic NPCs (+ claw_lamu, including beautified Amy!)
    # -----------------------------------------------------------------------
    for obj in all_main:
        set_hide_recursive(obj, False)

    out_prev_col = get_or_create_collection("PreviewOutfits")
    # Clean studio riser step for the 5 NPCs in the back row so every character is large & unobstructed!
    add_box("npc_riser", (0.0, 1.15, -2.5), (14.5, 2.30, 3.2), m["studio_riser"], out_prev_col, bevel=0.06)

    # Front Row (y=0.0, z=+1.35): All 7 everyday outfits + lamu_pet!
    player.location = t2b(-5.70, 0.0, 1.35)
    hide_outfit_in_tree(player, "outfit_overalls")
    lamu.location = t2b(-4.72, 0.0, 1.62)

    front_specs = [
        ("prev_stu_", "outfit_student", -3.45),
        ("prev_mol_", "outfit_molele", -1.80),
        ("prev_sum_", "outfit_summer", -0.15),
        ("prev_rc_", "outfit_raincoat", 1.55),
        ("prev_hd_", "outfit_hoodie", 3.30),
        ("prev_sl_", "outfit_sailor", 5.05),
    ]
    for pfx, oid, xp in front_specs:
        dup = duplicate_hierarchy(player, out_prev_col, pfx, pos=(xp, 0.0, 1.35), rot_y=0.0)
        hide_outfit_in_tree(dup, oid)

    # Back Riser Row (y=2.30, z=-1.85): All 5 Classic NPCs!
    claw.location = t2b(-4.15, 2.30, -1.85)
    aier.location = t2b(-1.90, 2.30, -1.85)
    amy.location = t2b(0.10, 2.30, -1.85)
    tutu.location = t2b(2.15, 2.30, -1.85)
    jessie.location = t2b(4.30, 2.30, -1.85)

    setup_cycles_render(1920, 960, samples=32)
    cam_all = add_camera("CamShowcase", (-0.15, 3.10, 18.8), (-0.15, 1.90, 0.0), lens=44.0, col=studio_col)
    bpy.context.scene.camera = cam_all
    render_to("characters_v4_showcase.png")

    # -----------------------------------------------------------------------
    # Clean up ALL studio & preview helpers, zero all 7 roots, unhide all 7 outfits,
    # save characters.blend and export characters.glb!
    # -----------------------------------------------------------------------
    remove_collection_recursive(out_prev_col)
    remove_collection_recursive(studio_col)

    for nm in ("player_mole", "lamu_pet", "npc_claw", "npc_aier", "npc_amy", "npc_tutu", "npc_jessie"):
        obj = bpy.data.objects.get(nm)
        if obj:
            obj.location = t2b(0.0, 0.0, 0.0)
            obj.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
            set_hide_recursive(obj, False)

    save_blend("characters.blend")
    export_glb("characters.glb")
    verify_glb_contract("/home/antigravity/mole_love_church/exports/characters.glb")


if __name__ == "__main__":
    main()
