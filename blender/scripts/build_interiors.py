#!/usr/bin/env python3
"""Build all 4 interactive interiors matching classic Mole's World 2D maps in Blender 4.0.2:
  1. church_interior.glb  (18.webp  - 爱心教堂内部)
  2. police_interior.glb  (44-1.webp - 警察局 / 摩尔庄园警署)
  3. press_interior.glb   (45-1.webp - 摩尔报社)
  4. guide_interior.glb   (46-1.webp - 爱心向导社)
"""
import math
import os
import sys
import bpy
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_bpy import (
    clear_scene, get_or_create_collection, make_mat, _apply_common, t2b,
    add_empty, add_box, add_cyl, add_sphere, add_torus, add_sign_plane,
    add_floor_plane, add_arch_door, add_cross_3d, add_heart_3d,
    add_mushroom_stool, add_lathe, add_leaf_cluster, add_arch_molding,
    add_uv_disc, add_bunting_garland, add_sunbeam_shaft, merge_static_by_material,
    add_camera, add_area_light,
    setup_world_sky, setup_cycles_render, render_to, save_blend, export_glb,
)


def build_church_interior():
    clear_scene()
    col = get_or_create_collection("ChurchInterior")
    m = {
        "tile": make_mat("ChurchTile", (0.93, 0.92, 0.87), roughness=0.45, texture_path="church_tiles.png", uv_scale=(4, 4)),
        "carpet": make_mat("ChurchCarpet", (0.76, 0.14, 0.18), roughness=0.86, texture_path="church_carpet.png", repeat=False),
        "crimson": make_mat("CrimsonPlain", (0.74, 0.14, 0.18), roughness=0.88),
        "wall": make_mat("ChurchWall", (0.92, 0.89, 0.82), roughness=0.72),
        "wainscot": make_mat("WainscotWood", (0.48, 0.28, 0.14), roughness=0.62),
        "pew": make_mat("PewWood", (0.58, 0.34, 0.16), roughness=0.58),
        "gold": make_mat("ChurchGold", (0.98, 0.78, 0.22), roughness=0.26, metallic=0.82),
        "marble": make_mat("AltarMarble", (0.96, 0.94, 0.88), roughness=0.35),
        "sg_center": make_mat("StainedCenter", texture_path="stained_glass_center.png", emission=(1, 1, 1), emission_strength=0.95, roughness=0.2, repeat=False),
        "sg_side": make_mat("StainedSide", texture_path="stained_glass_side.png", emission=(1, 1, 1), emission_strength=0.80, roughness=0.2, repeat=False),
        "lamu_med": make_mat("ChurchLamuMed", texture_path="church_lamu_medallion.png", roughness=0.35, repeat=False),
        "pillar": make_mat("StonePillar", (0.88, 0.86, 0.82), roughness=0.55),
        "rose": make_mat("RoseRed", (0.90, 0.18, 0.26), roughness=0.50),
        "leaf": make_mat("ChurchLeaf", (0.28, 0.68, 0.26), roughness=0.72),
        "pot": make_mat("PotBlue", (0.46, 0.64, 0.78), roughness=0.52),
        "heart_w": make_mat("DonationWhite", (0.97, 0.95, 0.92), roughness=0.48),
        "sunbeam": make_mat("SunbeamGlow", (1.0, 0.92, 0.58), roughness=1.0, specular=0.0, emission=(1.0, 0.90, 0.50), emission_strength=0.45, alpha=0.22),
        "lamp_glow": make_mat("LampGlow", (1.0, 0.93, 0.64), roughness=0.2, emission=(1.0, 0.88, 0.48), emission_strength=2.2),
        "wax": make_mat("CandleWax", (0.98, 0.95, 0.86), roughness=0.55),
    }

    add_floor_plane("ch_floor", (0, 0, 0.5), 16.0, 14.0, m["tile"], col)
    add_box("ch_back_wall", (0, 3.6, -5.8), (15.6, 7.2, 0.5), m["wall"], col)
    add_box("ch_left_wall", (-7.6, 3.6, 0.4), (0.5, 7.2, 12.8), m["wall"], col)
    add_box("ch_right_wall", (7.6, 3.6, 0.4), (0.5, 7.2, 12.8), m["wall"], col)
    add_box("ch_wain_b", (0, 1.0, -5.5), (15.0, 2.0, 0.18), m["wainscot"], col)
    add_box("ch_wain_l", (-7.3, 1.0, 0.4), (0.18, 2.0, 12.2), m["wainscot"], col)
    add_box("ch_wain_r", (7.3, 1.0, 0.4), (0.18, 2.0, 12.2), m["wainscot"], col)

    # 3 Tall Gothic-arched stained-glass windows along apse
    add_box("sg_frame_c", (0.0, 4.05, -5.50), (3.25, 4.7, 0.18), m["wainscot"], col, bevel=0.05)
    add_sign_plane("sg_win_center", (0.0, 4.05, -5.36), 3.02, 4.45, m["sg_center"], col=col)
    add_arch_molding("sg_arch_c", (0.0, 1.80, -5.34), 3.05, 3.70, 1.05, 0.24, 0.24, m["pillar"], segs=12, col=col)
    for side, wx, ry in (("L", -4.15, 0.24), ("R", 4.15, -0.24)):
        add_box(f"sg_frame_{side}", (wx, 4.00, -5.18), (2.48, 4.5, 0.18), m["wainscot"], col, rot_y=ry, bevel=0.05)
        off_x = math.sin(ry) * 0.14
        off_z = math.cos(ry) * 0.14
        add_sign_plane(f"sg_win_{side}", (wx + off_x, 4.00, -5.18 + off_z), 2.28, 4.25, m["sg_side"], rot_y=ry, col=col)
        add_arch_molding(f"sg_arch_{side}", (wx + off_x, 1.88, -5.18 + off_z), 2.30, 3.55, 0.85, 0.22, 0.22, m["pillar"], segs=10, col=col, rot_y=ry)

    # Fluted stone columns (back pair + front pair with gold-rimmed oval Lamu medallions!)
    col_prof = [(0.44, 0.0), (0.44, 6.2), (0.48, 6.5)]
    for side, px in (("L", -5.9), ("R", 5.9)):
        add_lathe(f"ch_col_{side}", (px, 0.0, -3.9), col_prof, m["pillar"], segs=20, col=col, rib_amp=0.05, rib_count=10)
        add_cyl(f"ch_col_base_{side}", (px, 0.25, -3.9), 0.62, 0.5, m["gold"], verts=14, col=col)
        add_cyl(f"ch_col_cap_{side}", (px, 6.5, -3.9), 0.66, 0.55, m["gold"], verts=14, col=col)
        # Sculpted rose clusters + green ivy leaves climbing columns
        for idx, ry in enumerate((1.6, 2.8, 4.0)):
            rx = px + (0.42 if side == "L" else -0.42)
            add_leaf_cluster(f"ch_rleaf_{side}_{idx}", (rx, ry, -3.56), 7, (0.24, 0.22, 0.18), 0.22, m["leaf"], col=col, seed=10 + idx)
            for dx, dy in ((0.0, 0.05), (-0.12, -0.06), (0.12, -0.06)):
                add_sphere(f"ch_rose_{side}_{idx}_{dx}", (rx + dx, ry + dy, -3.48), 0.12, m["rose"], segs=8, rings=6, col=col)
        # Cherub ornament high on column
        add_sphere(f"ch_cherub_{side}", (px, 5.1, -3.42), 0.34, m["gold"], segs=12, rings=8, col=col)
        add_box(f"ch_wing_l_{side}", (px - 0.44, 5.20, -3.55), (0.55, 0.26, 0.08), m["gold"], col, rot_xyz=(0, 0, 0.35), bevel=0.03)
        add_box(f"ch_wing_r_{side}", (px + 0.44, 5.20, -3.55), (0.55, 0.26, 0.08), m["gold"], col, rot_xyz=(0, 0, -0.35), bevel=0.03)

    # Front framing columns with gold-rimmed oval Lamu medallions (matching 18.webp!)
    for side, px in (("FL", -6.55), ("FR", 6.55)):
        add_lathe(f"ch_fcol_{side}", (px, 0.0, 1.8), col_prof, m["pillar"], segs=18, col=col, rib_amp=0.05, rib_count=10)
        add_cyl(f"ch_fcol_b_{side}", (px, 0.24, 1.8), 0.58, 0.48, m["gold"], verts=14, col=col)
        add_sign_plane(f"ch_lamu_med_{side}", (px + (0.25 if side == "FL" else -0.25), 4.65, 2.28), 1.05, 1.25, m["lamu_med"], rot_y=(0.35 if side == "FL" else -0.35), col=col)

    # Raised semi-circular crimson-carpeted altar stage (y = 0.65)
    add_cyl("altar_stage", (0.0, 0.325, -3.2), 4.45, 0.65, m["crimson"], verts=28, col=col)
    add_torus("altar_trim", (0.0, 0.63, -3.2), 4.45, 0.08, m["gold"], major_seg=32, minor_seg=8, col=col)
    for side, sx in (("L", -3.7), ("R", 3.7)):
        for s in range(3):
            add_box(f"altar_step_{side}_{s}", (sx, 0.12 + s * 0.20, -0.45 - s * 0.52), (1.35, 0.22, 0.60), m["gold"], col, bevel=0.03)
        add_cyl(f"altar_rail_p_{side}", (sx + (0.68 if side == "R" else -0.68), 0.72, -0.35), 0.07, 1.35, m["gold"], verts=10, col=col)
        add_sphere(f"altar_rail_b_{side}", (sx + (0.68 if side == "R" else -0.68), 1.44, -0.35), 0.13, m["gold"], segs=10, rings=8, col=col)

    add_floor_plane("central_carpet", (0.0, 0.02, 2.2), 2.55, 7.6, m["carpet"], col)

    # White marble altar table with gold scalloped cloth
    add_box("altar_table_base", (0.0, 1.05, -2.95), (2.25, 0.85, 1.05), m["marble"], col, bevel=0.08)
    add_box("altar_table_top", (0.0, 1.54, -2.95), (2.72, 0.20, 1.35), m["marble"], col, bevel=0.06)
    add_box("altar_cloth", (0.0, 1.44, -2.42), (1.75, 0.48, 0.08), m["gold"], col, bevel=0.02)

    # Carved wooden lectern + open gold-edged Bible (stage left)
    lec_prof = [(0.36, 0.0), (0.32, 0.12), (0.14, 0.35), (0.20, 0.68), (0.14, 0.96), (0.26, 1.05)]
    add_lathe("lectern_pole", (-2.6, 0.65, -3.5), lec_prof, m["pew"], segs=12, col=col)
    add_box("lectern_top", (-2.6, 1.72, -3.5), (0.92, 0.10, 0.66), m["pew"], col, rot_xyz=(0.35, 0, 0), bevel=0.02)
    add_box("bible_cover", (-2.6, 1.78, -3.5), (0.78, 0.06, 0.54), m["gold"], col, rot_xyz=(0.35, 0, 0))
    add_box("bible_page_l", (-2.78, 1.84, -3.49), (0.34, 0.06, 0.48), m["marble"], col, rot_xyz=(0.35, 0, 0.14))
    add_box("bible_page_r", (-2.42, 1.84, -3.49), (0.34, 0.06, 0.48), m["marble"], col, rot_xyz=(0.35, 0, -0.14))

    add_cross_3d("altar_golden_cross", (-1.15, 2.05, -4.35), 1.45, m["gold"], col)

    # Ornate white heart-emblem donation chest (stage right)
    add_box("donation_chest", (3.25, 1.04, -3.55), (1.18, 0.78, 0.88), m["heart_w"], col, bevel=0.06)
    add_cyl("donation_lid", (3.25, 1.44, -3.55), 0.44, 1.22, m["heart_w"], verts=14, col=col, rot_xyz=(0, 0, math.pi / 2.0))
    bpy.data.objects["donation_lid"].scale = (0.55, 1.0, 1.0)
    add_box("donation_band_l", (2.78, 1.15, -3.55), (0.10, 0.96, 0.92), m["gold"], col)
    add_box("donation_band_r", (3.72, 1.15, -3.55), (0.10, 0.96, 0.92), m["gold"], col)
    add_heart_3d("donation_heart", (3.25, 1.20, -3.06), 0.48, m["rose"], col)

    # Sculpted leafy potted plants flanking stage stairs
    for side, px in (("L", -2.55), ("R", 2.55)):
        add_cyl(f"pot_{side}", (px, 0.92, -0.95), 0.32, 0.54, m["pot"], verts=14, radius_top=0.40, col=col)
        add_torus(f"pot_rim_{side}", (px, 1.19, -0.95), 0.40, 0.06, m["marble"], major_seg=16, minor_seg=6, col=col)
        add_leaf_cluster(f"plant_{side}", (px, 1.56, -0.95), 22, (0.48, 0.52, 0.48), 0.34, m["leaf"], col=col, seed=20 if side == "L" else 21)

    # 6 carved wooden pews with side-scrolls & gold finials
    for side, px in (("L", -4.0), ("R", 4.0)):
        for i, pz in enumerate((0.9, 2.3, 3.7)):
            add_box(f"pew_seat_{side}_{i}", (px, 0.48, pz), (2.85, 0.16, 0.72), m["pew"], col, bevel=0.04)
            add_box(f"pew_back_{side}_{i}", (px, 0.92, pz + 0.30), (2.85, 0.82, 0.14), m["wainscot"], col, bevel=0.04)
            add_box(f"pew_trim_{side}_{i}", (px, 1.32, pz + 0.30), (2.88, 0.10, 0.18), m["pew"], col, bevel=0.03)
            for lx in (-1.32, 1.32):
                add_box(f"pew_leg_{side}_{i}_{lx}", (px + lx, 0.46, pz), (0.16, 0.92, 0.82), m["wainscot"], col, bevel=0.04)
                # Carved scroll volute on front of armrest
                add_cyl(f"pew_scroll_{side}_{i}_{lx}", (px + lx, 0.74, pz - 0.36), 0.16, 0.18, m["pew"], verts=12, col=col, rot_xyz=(0, 0, math.pi / 2.0))
                add_sphere(f"pew_knob_{side}_{i}_{lx}", (px + lx, 1.44, pz + 0.30), 0.13, m["gold"], segs=8, rings=6, col=col)

    add_arch_door("ch_exit_door", (-7.18, 0.0, 2.2), 2.1, 3.1, m["wainscot"], m["pew"], m["gold"], col, rot_y=math.pi / 2.0)

    # === v3 CHURCH ATMOSPHERE & DEPTH UPGRADES ===
    # 1. Dark-wood ribbed Gothic ceiling arch trusses + ridge beam
    for zi, rz in enumerate((-4.2, -1.4, 1.4)):
        add_arch_molding(f"ch_ceil_rib_{zi}", (0.0, 5.75, rz), 14.3, 0.25, 1.38, 0.34, 0.30, m["wainscot"], segs=12, col=col)
    add_box("ch_ceil_ridge", (0.0, 7.22, -1.0), (0.36, 0.36, 11.2), m["wainscot"], col, bevel=0.04)

    # 2. Ornate hanging golden cathedral chandelier (y ≈ 5.4) with warm glowing candle orbs
    chand = add_empty("ch_chandelier", (0.0, 5.25, 0.45), col)
    add_cyl("chand_rod", (0, 1.15, 0), 0.055, 2.2, m["gold"], verts=8, col=col, parent=chand)
    add_sphere("chand_hub", (0, 0.0, 0), 0.26, m["gold"], segs=12, rings=8, col=col, parent=chand)
    add_sphere("chand_drop", (0, -0.34, 0), 0.14, m["gold"], segs=10, rings=8, col=col, parent=chand)
    add_torus("chand_ring_out", (0, 0.05, 0), 1.42, 0.065, m["gold"], major_seg=24, minor_seg=8, col=col, parent=chand)
    add_torus("chand_ring_in", (0, 0.48, 0), 0.72, 0.05, m["gold"], major_seg=18, minor_seg=6, col=col, parent=chand)
    for ci in range(8):
        ang = ci * math.tau / 8.0
        cx, cz = math.cos(ang) * 1.42, math.sin(ang) * 1.42
        # Radial gold spoke + suspension rod
        add_box(f"chand_sp_{ci}", (cx * 0.5, 0.05, cz * 0.5), (1.42, 0.05, 0.05), m["gold"], col, chand, rot_y=-ang)
        add_cyl(f"chand_cup_{ci}", (cx, 0.12, cz), 0.12, 0.08, m["gold"], verts=10, col=col, parent=chand)
        add_cyl(f"chand_wax_{ci}", (cx, 0.30, cz), 0.055, 0.30, m["wax"], verts=8, col=col, parent=chand)
        add_sphere(f"chand_flm_{ci}", (cx, 0.52, cz), 0.105, m["lamp_glow"], segs=8, rings=6, scale=(0.85, 1.35, 0.85), col=col, parent=chand)

    # 3. Flanking golden 3-branch altar candelabra (clear of Father Claw & altar!)
    cand_prof = [(0.26, 0.0), (0.22, 0.10), (0.08, 0.25), (0.12, 0.75), (0.07, 1.35), (0.14, 1.48)]
    for side, cx in (("L", -1.62), ("R", 1.62)):
        cg = add_empty(f"ch_candelabra_{side}", (cx, 0.65, -3.15), col)
        add_lathe(f"cand_stand_{side}", (0, 0, 0), cand_prof, m["gold"], segs=12, col=col, parent=cg)
        add_box(f"cand_bar_{side}", (0, 1.46, 0), (0.68, 0.06, 0.06), m["gold"], col, cg, bevel=0.02)
        for bi, bx in enumerate((-0.32, 0.0, 0.32)):
            cy_off = 1.64 if bi == 1 else 1.58
            add_cyl(f"cand_w_{side}_{bi}", (bx, cy_off, 0), 0.045, 0.26, m["wax"], verts=8, col=col, parent=cg)
            add_sphere(f"cand_f_{side}_{bi}", (bx, cy_off + 0.19, 0), 0.085, m["lamp_glow"], segs=8, rings=6, scale=(0.85, 1.35, 0.85), col=col, parent=cg)

    # 4. Warm glowing golden wall sconces along left & right chapel walls
    for side, sx in (("L", -7.24), ("R", 7.24)):
        inward = 0.26 if side == "L" else -0.26
        for si, sz in enumerate((-1.4, 2.0)):
            add_box(f"ch_sconce_p_{side}_{si}", (sx, 3.45, sz), (0.08, 0.44, 0.26), m["gold"], col, bevel=0.02)
            add_box(f"ch_sconce_a_{side}_{si}", (sx + inward * 0.55, 3.38, sz), (0.30, 0.06, 0.06), m["gold"], col)
            add_cyl(f"ch_sconce_c_{side}_{si}", (sx + inward, 3.55, sz), 0.055, 0.26, m["wax"], verts=8, col=col)
            add_sphere(f"ch_sconce_g_{side}_{si}", (sx + inward, 3.76, sz), 0.12, m["lamp_glow"], segs=8, rings=6, scale=(0.9, 1.3, 0.9), col=col)

    # 5. 3 Slanted translucent golden stained-glass sunbeam light shafts (`anim_sunbeam_0/1/2`)
    add_sunbeam_shaft("anim_sunbeam_0", (-4.05, 5.10, -4.90), (-2.35, 0.70, -1.15), 1.15, 1.85, m["sunbeam"], col=col)
    add_sunbeam_shaft("anim_sunbeam_1", (0.0, 5.25, -5.05), (0.0, 0.70, -0.55), 1.55, 2.35, m["sunbeam"], col=col)
    add_sunbeam_shaft("anim_sunbeam_2", (4.05, 5.10, -4.90), (2.35, 0.70, -1.15), 1.15, 1.85, m["sunbeam"], col=col)

    merge_static_by_material(col)

    setup_world_sky((0.35, 0.28, 0.24), strength=0.6)
    add_area_light("AltarSun", (0, 6.2, -3.6), (0, 0.8, 1.2), energy=360.0, color=(1.0, 0.92, 0.74), size=5.5)
    add_area_light("FrontFill", (0, 6.0, 8.0), (0, 1.2, -2.0), energy=220.0, color=(0.95, 0.94, 1.0), size=9.0)

    setup_cycles_render(960, 560, samples=24)
    add_camera("CamChurchInt", (0.0, 6.2, 11.4), (0.0, 1.8, -2.2), lens=28.0)
    save_blend("church_interior.blend")
    export_glb("church_interior.glb")
    render_to("church_interior.png")


def build_police_interior():
    clear_scene()
    col = get_or_create_collection("PoliceInterior")
    m = {
        "floor": make_mat("PolFloor", texture_path="wood_planks_police.png", roughness=0.62, uv_scale=(3.5, 3.5)),
        "wall": make_mat("PolWall", (0.95, 0.89, 0.74), roughness=0.76),
        "wainscot": make_mat("PolWain", (0.64, 0.36, 0.18), roughness=0.65),
        "beam": make_mat("PolBeam", (0.50, 0.28, 0.14), roughness=0.72),
        "sofa_blue": make_mat("PolSofaBlue", (0.14, 0.44, 0.80), roughness=0.66),
        "sofa_blue_hi": make_mat("PolSofaBlueHi", (0.22, 0.56, 0.92), roughness=0.64),
        "cabinet_g": make_mat("PolCabGreen", (0.36, 0.68, 0.38), roughness=0.58),
        "cabinet_gd": make_mat("PolCabGreenDark", (0.24, 0.52, 0.28), roughness=0.60),
        "wood": make_mat("PolWood", (0.72, 0.46, 0.20), roughness=0.55),
        "gold": make_mat("PolGold", (0.98, 0.78, 0.22), roughness=0.25, metallic=0.84),
        "silver": make_mat("PolSilver", (0.78, 0.84, 0.90), roughness=0.30, metallic=0.78),
        "rug_w": make_mat("PolRugWhite", (0.95, 0.94, 0.90), roughness=0.88),
        "rug_p": make_mat("PolRugPurple", (0.38, 0.28, 0.64), roughness=0.88),
        "chair_red": make_mat("PolChairRed", (0.76, 0.18, 0.22), roughness=0.62),
        "lamp_g": make_mat("BankerLampGreen", (0.14, 0.74, 0.32), roughness=0.28, emission=(0.18, 0.85, 0.38), emission_strength=0.65),
        "lamp_cyan": make_mat("BoardLampCyan", (0.38, 0.88, 0.98), roughness=0.2, emission=(0.38, 0.88, 0.98), emission_strength=1.2),
        "win_sky": make_mat("WinSkyView", (0.56, 0.84, 0.98), roughness=0.2, emission=(0.62, 0.88, 1.0), emission_strength=0.65),
        "win_mtn": make_mat("WinPoliceMtn", texture_path="win_police_mountain.png", roughness=0.25, emission=(1, 1, 1), emission_strength=0.55, repeat=False),
        "leaf": make_mat("PolPlant", (0.26, 0.68, 0.24), roughness=0.72),
        "ledger": make_mat("LedgerBlack", (0.16, 0.18, 0.22), roughness=0.52),
        "paper": make_mat("CasePaper", (0.86, 0.74, 0.52), roughness=0.85),
        "rope": make_mat("RopeTan", (0.82, 0.68, 0.38), roughness=0.88),
        "cap_blue": make_mat("PoliceCap", (0.18, 0.32, 0.56), roughness=0.55),
        "board": make_mat("SignPolBoard", texture_path="sign_police_board.png", roughness=0.55, repeat=False),
        "portrait": make_mat("SignPolPort", texture_path="sign_police_portrait.png", roughness=0.5, repeat=False),
        "emblem": make_mat("SignPolEmb", texture_path="sign_police_emblem.png", roughness=0.45, repeat=False),
        "cert": make_mat("SignPolCert", texture_path="sign_police_cert.png", roughness=0.55, repeat=False),
        "mat_smc": make_mat("MatSMC", texture_path="mat_smc.png", roughness=0.85, repeat=False),
        "plate": make_mat("PlateAier", texture_path="plate_aier.png", roughness=0.45, repeat=False),
        "patrol_map": make_mat("SignPatrolMap", texture_path="sign_patrol_map.png", roughness=0.55, repeat=False),
        "lamp_glow": make_mat("LampGlow", (1.0, 0.94, 0.68), roughness=0.2, emission=(1.0, 0.92, 0.58), emission_strength=2.0),
        "sunbeam": make_mat("SunbeamGlow", (1.0, 0.95, 0.76), roughness=1.0, specular=0.0, emission=(1.0, 0.94, 0.70), emission_strength=0.34, alpha=0.14),
    }

    add_floor_plane("pol_floor", (0, 0, 0.4), 14.0, 12.2, m["floor"], col)
    add_box("pol_back_w", (0, 3.1, -5.2), (13.8, 6.2, 0.45), m["wall"], col)
    add_box("pol_left_w", (-6.7, 3.1, 0.4), (0.45, 6.2, 11.8), m["wall"], col)
    add_box("pol_right_w", (6.7, 3.1, 0.4), (0.45, 6.2, 11.8), m["wall"], col)
    add_box("pol_wain_b", (0, 0.85, -4.92), (13.2, 1.7, 0.16), m["wainscot"], col)
    add_box("pol_wain_l", (-6.42, 0.85, 0.4), (0.16, 1.7, 11.2), m["wainscot"], col)
    add_box("pol_wain_r", (6.42, 0.85, 0.4), (0.16, 1.7, 11.2), m["wainscot"], col)
    for bx in (-6.3, -1.8, 2.8, 6.3):
        add_box(f"pol_pillar_{bx}", (bx, 3.1, -4.85), (0.36, 6.2, 0.36), m["beam"], col)

    # Lower-left exit staircase + SMC doormat
    add_floor_plane("pol_mat_smc", (-4.9, 0.03, 3.65), 1.9, 1.05, m["mat_smc"], col)
    for i in range(4):
        add_box(f"pol_exit_s_{i}", (-5.0, -0.05 - i * 0.18, 4.45 + i * 0.36), (1.9, 0.18, 0.42), m["wood"], col)
    for rx in (-3.95, -5.95):
        add_cyl(f"pol_rail_p_{rx}", (rx, 0.65, 3.85), 0.08, 1.3, m["gold"], verts=10, col=col)
        add_sphere(f"pol_rail_b_{rx}", (rx, 1.35, 3.85), 0.14, m["gold"], segs=10, rings=8, col=col)
    add_box("pol_rail_bar", (-4.95, 1.08, 3.85), (1.95, 0.12, 0.14), m["gold"], col, bevel=0.03)

    # Left wall tall arched window + coiled climbing rope & hook
    add_box("pol_lwin", (-6.42, 2.95, 1.4), (0.18, 2.95, 2.15), m["win_sky"], col)
    add_box("pol_lwin_f1", (-6.35, 2.95, 1.4), (0.14, 3.05, 0.12), m["wood"], col)
    add_box("pol_lwin_f2", (-6.35, 2.95, 1.4), (0.14, 0.12, 2.25), m["wood"], col)
    add_torus("pol_rope", (-6.32, 3.2, -1.2), 0.45, 0.09, m["rope"], major_seg=18, minor_seg=8, col=col, rot_z=math.pi / 2.0)
    add_torus("pol_hook", (-6.32, 2.35, -1.2), 0.22, 0.06, m["silver"], major_seg=12, minor_seg=6, col=col, rot_z=math.pi / 2.0)

    # Back-left SCENIC MOUNTAIN & TREES WINDOW (`win_police_mountain.png`!) + display console
    add_box("pol_bwin_frame", (-3.85, 3.45, -4.96), (3.72, 2.72, 0.18), m["wood"], col, bevel=0.04)
    add_sign_plane("pol_bwin_scenic", (-3.85, 3.45, -4.84), 3.44, 2.46, m["win_mtn"], col=col)
    add_box("pol_console", (-3.85, 0.58, -4.15), (2.75, 1.15, 0.92), m["wood"], col, bevel=0.06)
    add_box("pol_console_top", (-3.85, 1.18, -4.15), (2.88, 0.14, 1.02), m["wall"], col, bevel=0.03)
    add_box("pol_prop_blaster", (-3.85, 1.36, -4.15), (1.75, 0.20, 0.16), m["beam"], col, bevel=0.03)

    # Detailed tall green filing cabinet (center-back) with 5 drawer fronts & brass handles
    add_box("pol_file_cab", (-0.95, 1.65, -4.45), (1.15, 3.3, 0.95), m["cabinet_g"], col, bevel=0.06)
    for di in range(5):
        dy = 0.45 + di * 0.58
        add_box(f"pol_fdrw_{di}", (-0.95, dy, -3.96), (0.94, 0.46, 0.06), m["cabinet_gd"], col, bevel=0.02)
        add_box(f"pol_fhnd_{di}", (-0.95, dy, -3.91), (0.26, 0.06, 0.06), m["gold"], col)

    # Chief Ai'er's desk on purple rug + rotary desk phone + banker's lamp + MOLE ledger + nameplate
    add_floor_plane("pol_rug_p", (1.2, 0.02, -2.0), 4.6, 2.8, m["rug_p"], col)
    add_box("pol_desk", (1.2, 0.62, -1.55), (2.55, 1.24, 1.12), m["wood"], col, bevel=0.06)
    add_box("pol_desk_top", (1.2, 1.25, -1.55), (2.70, 0.12, 1.24), m["beam"], col, bevel=0.03)
    add_sign_plane("pol_plate", (1.2, 0.92, -0.96), 1.18, 0.42, m["plate"], col=col)
    # Black MOLE ledger with gold spine/clasp
    add_box("pol_ledger", (1.95, 1.38, -1.52), (0.64, 0.14, 0.74), m["ledger"], col, rot_y=-0.12)
    add_box("pol_ledger_gold", (1.95, 1.46, -1.52), (0.42, 0.03, 0.16), m["gold"], col, rot_y=-0.12)
    # Green banker's lamp
    add_cyl("pol_lamp_base", (0.28, 1.34, -1.55), 0.16, 0.08, m["gold"], verts=10, col=col)
    add_cyl("pol_lamp_stem", (0.28, 1.54, -1.55), 0.05, 0.36, m["gold"], verts=8, col=col)
    add_box("pol_lamp_shade", (0.28, 1.76, -1.55), (0.48, 0.22, 0.30), m["lamp_g"], col, bevel=0.06)
    # Vintage rotary desk phone beside desk
    add_box("pol_phone_body", (-0.12, 2.15, -3.72), (0.46, 0.56, 0.32), m["ledger"], col, bevel=0.05)
    add_cyl("pol_phone_dial", (-0.12, 2.12, -3.54), 0.16, 0.05, m["silver"], verts=14, col=col, rot_xyz=(math.pi / 2.0, 0, 0))
    add_cyl("pol_phone_handset", (-0.12, 2.52, -3.68), 0.09, 0.58, m["gold"], verts=10, col=col, rot_xyz=(0, 0, math.pi / 2.0))
    # Chief's plush red-and-gold captain's chair behind desk
    add_box("pol_chair_frame", (1.2, 1.15, -3.25), (1.18, 1.48, 0.24), m["gold"], col, bevel=0.08)
    add_box("pol_chair_cush", (1.2, 1.15, -3.14), (0.98, 1.28, 0.16), m["chair_red"], col, bevel=0.08)

    # Back-right wall decorations: crossed-sword shield, portrait, honor certificate, POLICE emblem
    add_sign_plane("pol_portrait", (1.35, 3.75, -4.86), 1.75, 2.25, m["portrait"], col=col)
    add_sign_plane("pol_cert", (3.65, 4.18, -4.86), 1.38, 0.94, m["cert"], col=col)
    add_sign_plane("pol_emblem", (3.65, 2.72, -4.85), 1.35, 1.35, m["emblem"], col=col)
    # Crossed-sword heraldic shield
    add_box("pol_sword_1", (-0.15, 3.85, -4.92), (0.14, 1.85, 0.06), m["silver"], col, rot_xyz=(0, 0, 0.72))
    add_box("pol_sword_2", (-0.15, 3.85, -4.92), (0.14, 1.85, 0.06), m["silver"], col, rot_xyz=(0, 0, -0.72))
    add_box("pol_shield", (-0.15, 3.85, -4.84), (1.02, 1.24, 0.14), m["gold"], col, bevel=0.14)
    add_box("pol_shield_in", (-0.15, 3.85, -4.76), (0.74, 0.94, 0.06), m["wainscot"], col, bevel=0.08)

    # Plush tufted bright-blue sofa + 2 armchairs + coffee table over white rug
    add_floor_plane("pol_rug_w", (-0.8, 0.02, 1.6), 4.6, 3.2, m["rug_w"], col)
    add_box("pol_table", (-0.8, 0.42, 1.6), (2.45, 0.84, 1.25), m["wall"], col, bevel=0.08)
    add_box("pol_case_1", (-1.35, 0.88, 1.45), (0.72, 0.08, 0.56), m["paper"], col, rot_y=0.22)
    add_box("pol_case_2", (-0.25, 0.88, 1.72), (0.72, 0.08, 0.56), m["paper"], col, rot_y=-0.18)
    # Plush blue sofa (tufted cushions + rolled arms!)
    add_box("pol_sofa_base", (-0.8, 0.36, 3.05), (3.05, 0.44, 1.02), m["sofa_blue"], col, bevel=0.12)
    for cx in (-1.52, -0.80, -0.08):
        add_sphere(f"pol_sofa_cush_{cx}", (cx, 0.62, 2.98), 0.48, m["sofa_blue_hi"], segs=12, rings=8, scale=(0.95, 0.45, 0.95), col=col)
    add_box("pol_sofa_b", (-0.8, 1.02, 3.45), (3.05, 1.08, 0.42), m["sofa_blue"], col, bevel=0.18)
    for ax in (-2.28, 0.68):
        add_cyl(f"pol_sofa_arm_{ax}", (ax, 0.72, 3.05), 0.24, 1.05, m["sofa_blue_hi"], verts=12, col=col, rot_xyz=(math.pi / 2.0, 0, 0))
    for side, ax, ry in (("L", -2.9, 1.25), ("R", 1.35, -1.25)):
        add_box(f"pol_arm_{side}", (ax, 0.44, 1.65), (1.08, 0.52, 1.08), m["sofa_blue"], col, bevel=0.18, rot_y=ry)
        add_sphere(f"pol_arm_c_{side}", (ax, 0.68, 1.65), 0.46, m["sofa_blue_hi"], segs=12, rings=8, scale=(1.0, 0.45, 1.0), col=col)
        add_box(f"pol_armb_{side}", (ax + (-0.38 if side == "L" else 0.38), 0.96, 1.65), (0.36, 0.98, 1.05), m["sofa_blue"], col, bevel=0.14, rot_y=ry)

    # Right green sideboard cabinet + drawer fronts + sculpted gold trophy + leafy plant + woven basket with cap
    add_box("pol_sideboard", (5.55, 0.72, -0.15), (1.45, 1.44, 4.65), m["cabinet_g"], col, bevel=0.06)
    for zi in range(4):
        zz = -1.7 + zi * 1.05
        add_box(f"pol_sb_drw_{zi}", (4.80, 0.75, zz), (0.06, 0.95, 0.86), m["cabinet_gd"], col, bevel=0.02)
        add_sphere(f"pol_sb_kn_{zi}", (4.74, 0.75, zz), 0.06, m["gold"], segs=8, rings=6, col=col)
    # Sculpted golden trophy cup with twin handles
    trophy_prof = [(0.28, 0.0), (0.24, 0.14), (0.10, 0.26), (0.12, 0.40), (0.38, 0.72), (0.44, 0.92), (0.36, 0.96)]
    add_lathe("pol_trophy_cup", (5.45, 1.44, 0.15), trophy_prof, m["gold"], segs=16, col=col)
    for tz in (-0.28, 0.58):
        add_torus(f"pol_trophy_h_{tz}", (5.45, 2.08, tz), 0.16, 0.04, m["gold"], major_seg=12, minor_seg=6, col=col, rot_y=math.pi / 2.0)
    # Leafy potted plant on sideboard
    add_cyl("pol_pot", (5.48, 1.64, 1.35), 0.24, 0.38, m["silver"], verts=12, radius_top=0.28, col=col)
    add_leaf_cluster("pol_plant", (5.48, 2.04, 1.35), 16, (0.38, 0.35, 0.38), 0.28, m["leaf"], col=col, seed=44)
    # Woven basket + blue police cap
    add_cyl("pol_basket", (5.48, 1.56, -1.15), 0.38, 0.24, m["rope"], verts=14, radius_top=0.44, col=col)
    add_sphere("pol_cap", (5.48, 1.72, -1.15), 0.36, m["cap_blue"], segs=12, rings=8, scale=(1.1, 0.55, 1.2), col=col)

    # 警署公告栏 on right wall
    add_box("pol_board_frame", (6.26, 3.35, -0.15), (0.20, 2.65, 3.75), m["wood"], col, bevel=0.05)
    add_sign_plane("pol_board_face", (6.12, 3.35, -0.15), 3.52, 2.42, m["board"], rot_y=-math.pi / 2.0, col=col)
    add_sphere("pol_board_lamp", (6.16, 4.72, -0.15), 0.24, m["lamp_cyan"], segs=12, rings=8, col=col)

    # === v3 POLICE STATION DEPTH & STORYTELLING UPGRADES ===
    # 1. Richer wood baseboard molding & wainscot chair rail around all walls
    add_box("pol_base_b", (0, 0.12, -4.82), (13.1, 0.24, 0.14), m["beam"], col, bevel=0.02)
    add_box("pol_base_l", (-6.32, 0.12, 0.4), (0.14, 0.24, 11.1), m["beam"], col, bevel=0.02)
    add_box("pol_base_r", (6.32, 0.12, 0.4), (0.14, 0.24, 11.1), m["beam"], col, bevel=0.02)
    add_box("pol_rail_b", (0, 1.72, -4.84), (13.2, 0.12, 0.22), m["beam"], col, bevel=0.02)
    add_box("pol_rail_l", (-6.34, 1.72, 0.4), (0.22, 0.12, 11.2), m["beam"], col, bevel=0.02)
    add_box("pol_rail_r", (6.34, 1.72, 0.4), (0.22, 0.12, 11.2), m["beam"], col, bevel=0.02)

    # 2. Heavy timber ceiling beams + decorative knee-braces (y ≈ 5.65)
    for bi, bz in enumerate((-3.4, -0.4, 2.4)):
        add_box(f"pol_cbeam_{bi}", (0.0, 5.72, bz), (13.2, 0.36, 0.34), m["beam"], col, bevel=0.04)
        for side, bx in (("L", -6.12), ("R", 6.12)):
            add_box(f"pol_kbrace_{bi}_{side}", (bx, 5.26, bz), (0.68, 0.24, 0.22), m["beam"], col, rot_xyz=(0, 0, 0.72 if side == "L" else -0.72), bevel=0.02)

    # 3. Classic hanging green-glass brass detective pendant lamp over Ai'er's desk (clear of portrait face!)
    pl = add_empty("pol_detective_pendant", (1.2, 3.68, -1.55), col)
    add_cyl("pol_pend_rod", (0, 1.06, 0), 0.045, 2.08, m["gold"], verts=8, col=col, parent=pl)
    add_cyl("pol_pend_cap", (0, 0.16, 0), 0.16, 0.14, m["gold"], verts=12, radius_top=0.07, col=col, parent=pl)
    add_cyl("pol_pend_shade", (0, -0.02, 0), 0.54, 0.30, m["lamp_g"], verts=18, radius_top=0.16, col=col, parent=pl)
    add_torus("pol_pend_rim", (0, -0.16, 0), 0.54, 0.035, m["gold"], major_seg=18, minor_seg=6, col=col, parent=pl)
    add_sphere("pol_pend_bulb", (0, -0.14, 0), 0.15, m["lamp_glow"], segs=10, rings=8, col=col, parent=pl)

    # 4. Framed Love Plaza Patrol Map on the left wall (clear of rope & window!)
    add_box("pol_map_frame", (-6.38, 3.20, -3.10), (0.14, 1.72, 2.26), m["wood"], col, bevel=0.04)
    add_sign_plane("pol_map_face", (-6.29, 3.20, -3.10), 2.08, 1.54, m["patrol_map"], rot_y=math.pi / 2.0, col=col)

    # 5. Wooden coat stand with spare SMC police cap in back-right corner (zero walk blocking!)
    cs = add_empty("pol_coat_stand", (5.35, 0.0, -3.85), col)
    for ca in (0.0, 2.09, 4.18):
        add_box(f"pol_cs_leg_{ca:.1f}", (math.cos(ca) * 0.24, 0.14, math.sin(ca) * 0.24), (0.48, 0.12, 0.10), m["beam"], col, cs, rot_y=-ca, bevel=0.02)
    add_cyl("pol_cs_pole", (0, 1.15, 0), 0.075, 2.30, m["wood"], verts=10, radius_top=0.055, col=col, parent=cs)
    for hi, ha in enumerate((0.4, 2.0, 3.6, 5.1)):
        add_box(f"pol_cs_hook_{hi}", (math.cos(ha) * 0.16, 2.08, math.sin(ha) * 0.16), (0.28, 0.05, 0.05), m["gold"], col, cs, rot_xyz=(0, -ha, 0.45))
    add_sphere("pol_cs_cap", (0.0, 2.38, 0.0), 0.30, m["cap_blue"], segs=12, rings=8, scale=(1.12, 0.56, 1.18), col=col, parent=cs)
    add_box("pol_cs_visor", (0.0, 2.26, 0.26), (0.34, 0.06, 0.22), m["ledger"], col, cs, rot_xyz=(0.25, 0, 0), bevel=0.02)
    add_sphere("pol_cs_badge", (0.0, 2.40, 0.30), 0.065, m["gold"], segs=8, rings=6, col=col, parent=cs)
    add_cyl("pol_cs_coat", (-0.20, 1.50, 0.14), 0.20, 0.92, m["cap_blue"], verts=10, radius_top=0.10, col=col, parent=cs, rot_xyz=(0.08, 0, 0.12))

    # 6. Soft translucent sunlight beam streaming from left window
    add_sunbeam_shaft("pol_win_sunbeam", (-6.22, 3.55, 1.40), (-2.35, 0.04, 1.90), 1.65, 2.35, m["sunbeam"], col=col)

    merge_static_by_material(col)

    setup_world_sky((0.35, 0.30, 0.24), strength=0.55)
    add_area_light("PolMain", (0, 6.2, 4.0), (0.5, 0.8, -1.2), energy=380.0, color=(1.0, 0.94, 0.82), size=8.5)
    add_area_light("PolWin", (-5.5, 4.0, -3.5), (1.0, 1.0, 0.0), energy=180.0, color=(0.82, 0.94, 1.0), size=4.0)

    setup_cycles_render(960, 560, samples=24)
    add_camera("CamPoliceInt", (-0.2, 6.4, 10.6), (0.3, 1.6, -1.0), lens=28.0)
    save_blend("police_interior.blend")
    export_glb("police_interior.glb")
    render_to("police_interior.png")


def build_press_interior():
    clear_scene()
    col = get_or_create_collection("PressInterior")
    m = {
        "floor": make_mat("PressFloor", texture_path="wood_planks_press.png", roughness=0.66, uv_scale=(3.5, 3.5)),
        "wall": make_mat("PressWall", (0.86, 0.72, 0.50), roughness=0.78),
        "landing": make_mat("PressLandingBlue", (0.44, 0.68, 0.88), roughness=0.60),
        "wood": make_mat("PressWood", (0.76, 0.52, 0.24), roughness=0.58),
        "wood_d": make_mat("PressWoodDark", (0.48, 0.28, 0.14), roughness=0.66),
        "gold": make_mat("PressGold", (0.98, 0.78, 0.22), roughness=0.25, metallic=0.80),
        "silver": make_mat("PressSilver", (0.78, 0.82, 0.88), roughness=0.30, metallic=0.75),
        "sofa_br": make_mat("PressSofaBrown", (0.68, 0.36, 0.18), roughness=0.62),
        "sofa_br_hi": make_mat("PressSofaBrownHi", (0.78, 0.46, 0.24), roughness=0.60),
        "archive": make_mat("PressArchive", (0.52, 0.74, 0.56), roughness=0.62),
        "rug_pk": make_mat("PressRugPink", (0.94, 0.58, 0.74), roughness=0.88),
        "paper": make_mat("NewsWhite", (0.96, 0.94, 0.88), roughness=0.84),
        "pizza": make_mat("PizzaCheese", (0.98, 0.74, 0.22), roughness=0.55),
        "pepperoni": make_mat("PizzaPep", (0.86, 0.18, 0.16), roughness=0.45),
        "red_book": make_mat("RedBook", (0.84, 0.20, 0.22), roughness=0.52),
        "ink": make_mat("InkDark", (0.12, 0.18, 0.34), roughness=0.25),
        "cup_pink": make_mat("CupPink", (0.92, 0.42, 0.64), roughness=0.45),
        "cola": make_mat("ColaDark", (0.28, 0.14, 0.10), roughness=0.28),
        "blinds": make_mat("BlueBlinds", (0.38, 0.58, 0.76), roughness=0.55),
        "burlap": make_mat("MailBurlap", (0.78, 0.66, 0.42), roughness=0.92),
        "lamp_glow": make_mat("DeskLampGlow", (1.0, 0.96, 0.78), roughness=0.2, emission=(1.0, 0.95, 0.72), emission_strength=1.4),
        "reporter": make_mat("SignReporter", texture_path="sign_mole_reporter.png", roughness=0.48, repeat=False),
        "growth": make_mat("SignGrowth", texture_path="sign_press_growth.png", roughness=0.55, repeat=False),
        "drawers": make_mat("SignDrawers", texture_path="sign_archive_drawers.png", roughness=0.55, repeat=False),
        "mat_new": make_mat("MatNEW", texture_path="mat_new.png", roughness=0.88, repeat=False),
        "plate": make_mat("PlateTutu", texture_path="plate_tutu.png", roughness=0.45, repeat=False),
        "news_front": make_mat("NewsFrontPage", texture_path="news_frontpage.png", roughness=0.72, repeat=False),
        "news_cover2": make_mat("NewsCover2", texture_path="news_cover_2.png", roughness=0.58, repeat=False),
        "enamel_green": make_mat("NewsPendantGreen", (0.18, 0.56, 0.38), roughness=0.32),
        "win_blue": make_mat("DoorRoundWin", (0.54, 0.84, 0.98), roughness=0.2, emission=(0.54, 0.84, 0.98), emission_strength=0.45),
    }

    add_floor_plane("pr_floor", (0, 0, 0.3), 14.8, 12.2, m["floor"], col)
    add_box("pr_back_w", (0, 3.1, -5.4), (14.6, 6.2, 0.45), m["wall"], col)
    add_box("pr_left_w", (-7.1, 3.1, 0.3), (0.45, 6.2, 11.8), m["wall"], col)
    add_box("pr_right_w", (7.1, 3.1, 0.3), (0.45, 6.2, 11.8), m["wall"], col)

    # Growth-chart Mole Reporter poster on left wall (45-1.webp!)
    add_sign_plane("pr_growth_poster", (-6.84, 3.15, -2.2), 1.65, 3.25, m["growth"], rot_y=math.pi / 2.0, col=col)

    # Right blue Venetian blinds
    for i in range(9):
        add_box(f"pr_blind_{i}", (6.80, 1.85 + i * 0.42, -1.0), (0.14, 0.32, 4.4), m["blinds"], col, rot_xyz=(0, 0, 0.28))

    # Left raised light-blue wooden landing (y=0.9) + wooden stairs down to NEW oval doormat
    add_box("pr_landing", (-4.8, 0.45, -3.5), (4.6, 0.90, 4.1), m["landing"], col, bevel=0.05)
    for i in range(5):
        t = i / 4.0
        add_box(f"pr_step_{i}", (-5.3, 0.78 - t * 0.65, -1.1 + t * 1.9), (1.85, 0.20, 0.52), m["wood"], col, bevel=0.03)
    add_box("pr_land_rail", (-3.25, 1.38, -1.55), (2.4, 0.14, 0.14), m["gold"], col)
    for bx in (-4.2, -3.4, -2.6):
        add_cyl(f"pr_lp_{bx}", (bx, 1.12, -1.55), 0.08, 0.55, m["gold"], verts=8, col=col)
        add_sphere(f"pr_lb_{bx}", (bx, 1.48, -1.55), 0.13, m["gold"], segs=8, rings=6, col=col)
    add_floor_plane("pr_mat_new", (-5.1, 0.03, 3.6), 2.1, 1.15, m["mat_new"], col)

    # Upper-left arched exit door with round 4-pane window
    add_arch_door("pr_exit_door", (-4.2, 0.9, -5.05), 1.95, 2.75, m["wood_d"], m["wood"], m["gold"], col)
    add_cyl("pr_exit_win", (-4.2, 2.45, -4.96), 0.46, 0.08, m["win_blue"], verts=16, col=col, rot_xyz=(math.pi / 2.0, 0, 0))
    add_box("pr_exit_wmv", (-4.2, 2.45, -4.90), (0.06, 0.88, 0.04), m["wood_d"], col)
    add_box("pr_exit_wmh", (-4.2, 2.45, -4.90), (0.88, 0.06, 0.04), m["wood_d"], col)

    # Sculpted plush brown lounge armchair near stair foot (replaces giant plain sphere!)
    add_sphere("pr_chair_seat", (-3.75, 0.42, 0.72), 0.62, m["sofa_br_hi"], segs=14, rings=10, scale=(1.1, 0.58, 1.05), col=col)
    add_sphere("pr_chair_back", (-4.25, 0.95, 0.52), 0.58, m["sofa_br"], segs=14, rings=10, scale=(0.62, 1.15, 1.05), col=col, rot_y=0.35)
    add_sphere("pr_chair_arm_l", (-3.85, 0.68, 1.25), 0.34, m["sofa_br"], segs=10, rings=8, scale=(1.15, 0.72, 0.65), col=col)
    add_sphere("pr_chair_arm_r", (-3.55, 0.68, 0.18), 0.34, m["sofa_br"], segs=10, rings=8, scale=(1.15, 0.72, 0.65), col=col)

    # Framed Mole Reporter poster over brown leather sofa + camera with lens!
    add_box("pr_poster_f", (0.0, 3.75, -5.12), (3.15, 1.65, 0.12), m["wood_d"], col)
    add_sign_plane("pr_poster", (0.0, 3.75, -5.04), 2.95, 1.48, m["reporter"], col=col)
    add_box("pr_sofa", (0.0, 0.55, -3.75), (3.0, 0.68, 1.2), m["sofa_br"], col, bevel=0.22)
    add_box("pr_sofa_back", (0.0, 1.18, -4.22), (3.05, 1.15, 0.45), m["sofa_br"], col, bevel=0.18)
    add_box("pr_sofa_cam", (0.2, 1.02, -3.6), (0.44, 0.28, 0.24), m["ink"], col, bevel=0.04)
    add_cyl("pr_cam_lens", (0.2, 1.02, -3.44), 0.11, 0.16, m["silver"], verts=12, col=col, rot_xyz=(math.pi / 2.0, 0, 0))

    # Massive sage-green archive cabinet (2008-2015) back-right with 3D drawer handles
    add_box("pr_archive_body", (4.35, 2.15, -4.45), (4.85, 4.3, 1.35), m["archive"], col, bevel=0.06)
    add_sign_plane("pr_archive_face", (4.35, 1.35, -3.74), 4.6, 2.35, m["drawers"], col=col)
    for r in range(3):
        for c in range(3):
            hx = 2.82 + c * 1.53
            hy = 0.48 + r * 0.78
            add_box(f"pr_arch_h_{r}_{c}", (hx, hy, -3.70), (0.28, 0.06, 0.08), m["gold"], col)
    for r in (0, 1):
        for i in range(10):
            add_box(f"pr_mag_{r}_{i}", (2.4 + i * 0.42, 3.05 + r * 0.72, -3.78), (0.28, 0.55, 0.28), m["burlap"], col, bevel=0.02)

    # Central newsroom worktable
    add_box("pr_table_top", (0.6, 0.86, 0.05), (3.1, 0.18, 2.55), m["wood"], col, bevel=0.05)
    for lx in (-0.75, 1.95):
        for lz in (-1.0, 1.1):
            add_box(f"pr_tleg_{lx}_{lz}", (lx, 0.42, lz), (0.22, 0.84, 0.22), m["wood_d"], col)

    # Towering stack of newspapers with page dividers + crisp 《摩尔时报》 front-page cover on top!
    add_box("pr_news_stack", (0.55, 1.72, -0.35), (0.95, 1.65, 0.82), m["paper"], col, rot_y=0.14, bevel=0.03)
    for ni in range(5):
        add_box(f"pr_news_div_{ni}", (0.55, 1.15 + ni * 0.28, -0.35), (0.97, 0.035, 0.84), m["burlap"], col, rot_y=0.14)
    add_floor_plane("pr_news_top_cover", (0.55, 2.56, -0.35), 0.92, 0.80, m["news_front"], col=col, rot_y=0.14)
    add_floor_plane("pr_table_cover", (-0.1, 0.975, 0.65), 0.72, 0.72, m["news_front"], col=col, rot_y=-0.12)
    add_box("pr_scroll_hang", (-0.1, 0.96, 1.15), (0.65, 0.08, 0.85), m["paper"], col, rot_xyz=(0.25, 0, 0))

    # Rolled paper scrolls in striped pink-and-white cup!
    add_cyl("pr_scroll_cup", (-0.42, 1.18, -0.68), 0.22, 0.44, m["cup_pink"], verts=14, radius_top=0.25, col=col)
    add_torus("pr_cup_stripe", (-0.42, 1.18, -0.68), 0.24, 0.04, m["paper"], major_seg=14, minor_seg=6, col=col)
    for si, (sx, sz, tilt) in enumerate(((-0.48, -0.72, 0.14), (-0.36, -0.65, -0.12), (-0.42, -0.62, 0.08))):
        add_cyl(f"pr_roll_{si}", (sx, 1.48, sz), 0.07, 0.56, m["paper"], verts=10, col=col, rot_xyz=(tilt, 0, tilt))

    # Inkwell & white feather quill!
    add_cyl("pr_inkwell", (-0.38, 1.04, 0.18), 0.11, 0.18, m["ink"], verts=12, radius_top=0.07, col=col)
    add_box("pr_quill", (-0.28, 1.24, 0.16), (0.06, 0.46, 0.14), m["paper"], col, rot_xyz=(0.1, 0.2, -0.45), bevel=0.02)

    # Open pepperoni pizza box with red pepperoni slices!
    add_box("pr_pizza_box", (1.28, 1.00, 0.55), (0.85, 0.10, 0.78), m["wood"], col, rot_y=-0.22)
    add_box("pr_pizza_lid", (1.02, 1.28, 0.24), (0.85, 0.06, 0.74), m["wood"], col, rot_xyz=(0.85, -0.22, 0))
    add_cyl("pr_pizza", (1.28, 1.08, 0.55), 0.34, 0.05, m["pizza"], verts=16, col=col)
    for px, pz in ((1.18, 0.48), (1.38, 0.50), (1.26, 0.66), (1.36, 0.62), (1.18, 0.62)):
        add_cyl(f"pr_pep_{px}_{pz}", (px, 1.12, pz), 0.055, 0.02, m["pepperoni"], verts=8, col=col)

    # Iced drink cup with bent striped straw!
    add_cyl("pr_drink", (1.88, 1.12, 0.28), 0.14, 0.34, m["cola"], verts=12, radius_top=0.17, col=col)
    add_sphere("pr_drink_ice", (1.88, 1.30, 0.28), 0.15, m["paper"], segs=10, rings=8, scale=(1.0, 0.45, 1.0), col=col)
    add_cyl("pr_straw_v", (1.92, 1.44, 0.28), 0.025, 0.34, m["cup_pink"], verts=8, col=col)
    add_cyl("pr_straw_h", (2.02, 1.60, 0.28), 0.025, 0.22, m["paper"], verts=8, col=col, rot_xyz=(0, 0, 1.2))

    add_box("pr_red_book", (1.42, 1.04, -0.58), (0.55, 0.22, 0.65), m["red_book"], col, rot_y=0.25)

    # Articulated metal studio desk lamps (replaces floating white spheres!)
    for side, lx, lz, ang in (("L", -0.82, 0.65, -0.5), ("R", 1.88, -0.82, 2.5)):
        add_cyl(f"pr_lbase_{side}", (lx, 0.98, lz), 0.16, 0.06, m["silver"], verts=12, col=col)
        add_cyl(f"pr_larm1_{side}", (lx, 1.32, lz), 0.035, 0.68, m["silver"], verts=8, col=col, rot_xyz=(0.2, ang, 0.2))
        add_cyl(f"pr_lshade_{side}", (lx + (0.20 if side == "L" else -0.20), 1.62, lz), 0.22, 0.28, m["silver"], verts=12, radius_top=0.09, col=col, rot_xyz=(0.4, ang, -0.5 if side == "L" else 0.5))
        add_sphere(f"pr_lbulb_{side}", (lx + (0.24 if side == "L" else -0.24), 1.54, lz), 0.12, m["lamp_glow"], segs=10, rings=8, col=col)

    for sx, sz in ((-1.35, 1.65), (2.55, 1.55), (2.85, -0.35), (2.75, 0.45)):
        add_box(f"pr_stool_{sx}_{sz}", (sx, 0.46, sz), (0.62, 0.14, 0.58), m["wood"], col, bevel=0.03)
        add_box(f"pr_stooll_{sx}_{sz}", (sx, 0.24, sz), (0.48, 0.44, 0.42), m["wood_d"], col)

    # Right editor area: pink fringed rug + SCULPTED oak editor desk for Tutu + typewriter + desk lamp + swivel chair!
    add_floor_plane("pr_rug_pk", (4.5, 0.02, -0.3), 3.6, 3.8, m["rug_pk"], col)
    # Sculpted oak editor desk (fits inside collider x in [3.2, 4.4], z in [-1.6, 0.5]!)
    td = add_empty("pr_tutu_desk_grp", (3.85, 0.0, -0.55), col)
    add_box("pr_tutu_plinth", (0.0, 0.10, 0.0), (1.12, 0.20, 1.96), m["wood_d"], col, td, bevel=0.03)
    add_box("pr_tutu_body", (0.0, 0.68, 0.0), (1.06, 1.00, 1.88), m["wood"], col, td, bevel=0.04)
    # Recessed front panel border + corner pilasters facing -X
    for dz in (-0.86, 0.86):
        add_box(f"pr_tutu_pil_{dz:.2f}", (-0.54, 0.68, dz), (0.12, 1.02, 0.18), m["wood_d"], col, td, bevel=0.02)
    add_box("pr_tutu_panel_in", (-0.52, 0.68, 0.0), (0.06, 0.72, 1.44), m["wood_d"], col, td, bevel=0.02)
    # Inner side drawers with brass pulls
    for di, dy in enumerate((0.36, 0.68, 0.98)):
        add_box(f"pr_tutu_drw_{di}", (0.54, dy, 0.48), (0.05, 0.24, 0.62), m["wood_d"], col, td, bevel=0.01)
        add_sphere(f"pr_tutu_kn_{di}", (0.58, dy, 0.48), 0.04, m["gold"], segs=8, rings=6, col=col, parent=td)
    # Beveled overhanging oak desktop
    add_box("pr_tutu_top", (0.0, 1.24, 0.0), (1.28, 0.14, 2.12), m["wood"], col, td, bevel=0.05)
    add_box("pr_tutu_top_trim", (0.0, 1.16, 0.0), (1.20, 0.06, 2.02), m["wood_d"], col, td)
    # Crisp 兔兔主编 nameplate on recessed front panel AND facing south (+Z) on front edge for camera readability!
    add_box("pr_tutu_plate_bk", (-0.58, 0.86, 0.0), (0.06, 0.44, 1.06), m["gold"], col, td, bevel=0.02)
    add_sign_plane("pr_tutu_plate", (-0.62, 0.86, 0.0), 0.98, 0.38, m["plate"], rot_y=-math.pi / 2.0, col=col, parent=td)
    add_box("pr_tutu_plate_sbk", (0.0, 0.86, 0.98), (0.98, 0.40, 0.06), m["gold"], col, td, bevel=0.02)
    add_sign_plane("pr_tutu_plate_s", (0.0, 0.86, 1.02), 0.90, 0.34, m["plate"], col=col, parent=td)
    # Vintage sculpted typewriter (carriage roller, sloped keys & protruding news paper!)
    tw = add_empty("pr_typewriter_grp", (0.0, 1.32, -0.10), col, td)
    add_box("pr_tw_base", (0.0, 0.10, 0.0), (0.54, 0.20, 0.62), m["ink"], col, tw, bevel=0.04)
    add_box("pr_tw_keys", (-0.18, 0.14, 0.0), (0.24, 0.12, 0.50), m["silver"], col, tw, rot_xyz=(0, 0, -0.32), bevel=0.02)
    add_cyl("pr_tw_roller", (0.14, 0.26, 0.0), 0.08, 0.72, m["silver"], verts=12, col=col, parent=tw, rot_xyz=(math.pi / 2.0, 0, 0))
    add_box("pr_tw_paper", (0.18, 0.42, 0.0), (0.04, 0.34, 0.42), m["paper"], col, tw, rot_xyz=(0, 0, 0.22))
    # Editor brass desk lamp on Tutu's desk
    add_cyl("pr_tdl_b", (0.02, 1.34, 0.72), 0.14, 0.06, m["gold"], verts=10, col=col, parent=td)
    add_cyl("pr_tdl_s", (0.02, 1.56, 0.72), 0.04, 0.42, m["gold"], verts=8, col=col, parent=td)
    add_cyl("pr_tdl_sh", (-0.06, 1.78, 0.72), 0.24, 0.22, m["cup_pink"], verts=12, radius_top=0.10, col=col, parent=td)
    add_sphere("pr_tdl_gl", (-0.06, 1.68, 0.72), 0.10, m["lamp_glow"], segs=8, rings=6, col=col, parent=td)
    # Cushioned swivel editor chair behind Tutu (clear of Tutu at x=4.9!)
    ch = add_empty("pr_tutu_chair", (5.58, 0.0, -0.58), col)
    for ca in (0.0, 1.57, 3.14, 4.71):
        add_box(f"pr_ch_leg_{ca:.1f}", (math.cos(ca) * 0.22, 0.10, math.sin(ca) * 0.22), (0.44, 0.08, 0.08), m["silver"], col, ch, rot_y=-ca)
    add_cyl("pr_ch_stem", (0, 0.32, 0), 0.06, 0.42, m["silver"], verts=10, col=col, parent=ch)
    add_sphere("pr_ch_seat", (0, 0.56, 0), 0.44, m["cup_pink"], segs=14, rings=8, scale=(1.0, 0.36, 1.05), col=col, parent=ch)
    add_box("pr_ch_back", (0.36, 1.08, 0.0), (0.20, 0.92, 0.78), m["cup_pink"], col, ch, bevel=0.10)
    for az in (-0.42, 0.42):
        add_box(f"pr_ch_arm_{az:.2f}", (0.06, 0.80, az), (0.56, 0.09, 0.10), m["wood_d"], col, ch, bevel=0.02)

    # 2 Framed Classic 《摩尔时报》 Covers on back & left walls (both 100% visible in frame!)
    add_box("pr_cov1_f", (-2.38, 3.68, -5.12), (1.18, 1.32, 0.10), m["wood_d"], col, bevel=0.03)
    add_sign_plane("pr_cov1_img", (-2.38, 3.68, -5.05), 1.04, 1.18, m["news_front"], col=col)
    add_box("pr_cov2_f", (-6.84, 3.25, -0.15), (0.10, 1.72, 1.32), m["wood_d"], col, bevel=0.03)
    add_sign_plane("pr_cov2_img", (-6.77, 3.25, -0.15), 1.18, 1.56, m["news_cover2"], rot_y=math.pi / 2.0, col=col)

    # Heavy ceiling beams + 2 hanging vintage newsroom pendant lamps (clear of Mole Reporter poster!) + baseboards
    add_box("pr_base_b", (0, 0.12, -5.14), (14.1, 0.24, 0.14), m["wood_d"], col)
    add_box("pr_base_l", (-6.84, 0.12, 0.3), (0.14, 0.24, 11.4), m["wood_d"], col)
    for bi, bz in enumerate((-3.4, -0.3, 2.5)):
        add_box(f"pr_cbeam_{bi}", (0.0, 5.74, bz), (14.0, 0.34, 0.32), m["wood_d"], col, bevel=0.04)
    for pi, (lx, lz) in enumerate(((1.15, 0.55), (4.15, -0.45))):
        add_cyl(f"pr_pnd_r_{pi}", (lx, 4.95, lz), 0.04, 1.55, m["gold"], verts=8, col=col)
        add_cyl(f"pr_pnd_s_{pi}", (lx, 4.10, lz), 0.52, 0.28, m["enamel_green"], verts=16, radius_top=0.15, col=col)
        add_torus(f"pr_pnd_rim_{pi}", (lx, 3.97, lz), 0.52, 0.035, m["gold"], major_seg=18, minor_seg=6, col=col)
        add_sphere(f"pr_pnd_b_{pi}", (lx, 3.99, lz), 0.14, m["lamp_glow"], segs=10, rings=8, col=col)

    # Sculpted cinched burlap mailbag spilling crisp white envelopes!
    bag_prof = [
        (0.02, 0.0), (0.58, 0.05), (0.76, 0.35), (0.74, 0.72),
        (0.56, 0.98), (0.42, 1.12), (0.58, 1.30), (0.46, 1.34),
    ]
    add_lathe("pr_mailbag", (4.85, 0.0, 3.35), bag_prof, m["burlap"], segs=18, col=col, rib_amp=0.05, rib_count=7)
    add_torus("pr_mailbag_rope", (4.85, 1.12, 3.35), 0.44, 0.05, m["wood_d"], major_seg=16, minor_seg=6, col=col)
    for i, (ex, ey, ez, rx, ry) in enumerate([
        (4.70, 1.36, 3.25, 0.35, 0.2), (5.00, 1.38, 3.40, -0.25, 0.8),
        (4.85, 1.42, 3.18, 0.45, -0.4), (4.45, 0.05, 2.70, 0.0, 0.5),
        (3.85, 0.05, 2.35, 0.0, 1.1), (3.50, 0.05, 3.05, 0.0, -0.3),
        (4.15, 0.05, 1.75, 0.0, 0.7),
    ]):
        add_box(f"pr_env_{i}", (ex, ey, ez), (0.52, 0.05, 0.36), m["paper"], col, rot_xyz=(rx, ry, 0))

    merge_static_by_material(col)

    setup_world_sky((0.36, 0.28, 0.36), strength=0.55)
    add_area_light("PressKey", (0, 6.4, 4.2), (0.2, 0.8, -0.8), energy=380.0, color=(1.0, 0.94, 0.84), size=9.0)

    setup_cycles_render(960, 560, samples=24)
    add_camera("CamPressInt", (0.0, 6.4, 11.0), (0.2, 1.5, -0.8), lens=28.0)
    save_blend("press_interior.blend")
    export_glb("press_interior.glb")
    render_to("press_interior.png")


def build_guide_interior():
    clear_scene()
    col = get_or_create_collection("GuideInterior")
    m = {
        "floor": make_mat("GuideFloor", texture_path="wood_planks_guide.png", roughness=0.62, uv_scale=(3.5, 3.5)),
        "wall": make_mat("GuideLavender", (0.68, 0.56, 0.78), roughness=0.78),
        "stage": make_mat("GuideStageBlue", (0.24, 0.62, 0.88), roughness=0.52),
        "stage_side": make_mat("GuideStageWood", (0.70, 0.48, 0.24), roughness=0.62),
        "curtain": make_mat("GuideMagenta", (0.82, 0.24, 0.60), roughness=0.72),
        "curtain_d": make_mat("GuideMagentaDark", (0.66, 0.16, 0.46), roughness=0.74),
        "win_sky": make_mat("GuideWinSky", (0.62, 0.88, 0.98), roughness=0.2, emission=(0.62, 0.88, 0.98), emission_strength=0.65),
        "mush_o": make_mat("MushOrange", (0.94, 0.44, 0.14), roughness=0.52),
        "mush_spot": make_mat("MushSpotted", (0.94, 0.46, 0.14), roughness=0.50, texture_path="mush_spots_orange.png", uv_scale=(2.0, 1.5)),
        "mush_y": make_mat("MushYellow", (0.98, 0.76, 0.20), roughness=0.45),
        "mush_stem": make_mat("MushStem", (0.94, 0.82, 0.64), roughness=0.68),
        "sofa_pk": make_mat("GuideSofaPink", (0.94, 0.42, 0.74), roughness=0.62),
        "sofa_pk_hi": make_mat("GuideSofaPinkHi", (0.98, 0.56, 0.82), roughness=0.60),
        "wood": make_mat("GuideWood", (0.74, 0.50, 0.24), roughness=0.58),
        "wood_d": make_mat("GuideWoodDark", (0.48, 0.28, 0.12), roughness=0.66),
        "gold": make_mat("GuideGold", (0.98, 0.80, 0.22), roughness=0.25, metallic=0.80),
        "cream": make_mat("GuideCream", (0.96, 0.94, 0.86), roughness=0.85),
        "blue_soft": make_mat("WalkerBlue", (0.34, 0.68, 0.92), roughness=0.48),
        "wheel": make_mat("WheelDark", (0.28, 0.30, 0.34), roughness=0.52),
        "red_acc": make_mat("GuideRed", (0.90, 0.22, 0.26), roughness=0.48),
        "green_acc": make_mat("GuideGreen", (0.26, 0.72, 0.32), roughness=0.52),
        "board": make_mat("SignMushBoard", texture_path="sign_mushroom_board.png", roughness=0.5, repeat=False),
        "medal": make_mat("SignMedal", texture_path="sign_medal_exchange.png", roughness=0.5, repeat=False),
        "plate": make_mat("PlateJessie", texture_path="plate_jessie.png", roughness=0.45, repeat=False),
        "pod_sign": make_mat("SignGuidePod", texture_path="sign_guide_podium.png", roughness=0.45, repeat=False),
        "leaf": make_mat("GuidePlant", (0.30, 0.74, 0.30), roughness=0.72),
        "woven_rug": make_mat("GuideWovenRug", texture_path="guide_rug.png", roughness=0.86, repeat=False),
        "canopy": make_mat("StrollerCanopy", texture_path="stroller_canopy.png", roughness=0.58, repeat=False),
        "eye_black": make_mat("PlushEyeBlack", (0.06, 0.06, 0.08), roughness=0.14),
        "cheek_pink": make_mat("PlushCheekPink", (0.98, 0.54, 0.66), roughness=0.55),
        "lamp_glow": make_mat("LampGlow", (1.0, 0.95, 0.74), roughness=0.2, emission=(1.0, 0.93, 0.66), emission_strength=1.55),
        "cloud_glow": make_mat("CloudLightGlow", (1.0, 0.96, 0.84), roughness=0.55, emission=(1.0, 0.94, 0.72), emission_strength=0.38),
    }

    add_floor_plane("gd_floor", (0, 0, 0.3), 14.8, 12.2, m["floor"], col)
    add_box("gd_back_w", (0, 3.1, -5.2), (14.6, 6.2, 0.45), m["wall"], col)
    add_box("gd_left_w", (-7.1, 3.1, 0.3), (0.45, 6.2, 11.8), m["wall"], col)
    add_box("gd_right_w", (7.1, 3.1, 0.3), (0.45, 6.2, 11.8), m["wall"], col)

    # Tall windows + scalloped magenta curtain swags!
    for wx in (-3.6, 3.6):
        add_box(f"gd_win_{wx}", (wx, 3.4, -4.92), (3.1, 3.8, 0.14), m["win_sky"], col)
        # Scalloped curtain valances (3 puffed swags across top!)
        for si, sx in enumerate((-1.05, 0.0, 1.05)):
            add_sphere(f"gd_swag_{wx}_{si}", (wx + sx, 5.10, -4.74), 0.65, m["curtain"], segs=12, rings=8, scale=(1.1, 0.75, 0.42), col=col)
        # Gathered pleated side drapes
        for side, dx in (("l", -1.45), ("r", 1.45)):
            add_cyl(f"gd_drape_{wx}_{side}", (wx + dx, 3.2, -4.76), 0.32, 3.9, m["curtain"], verts=12, col=col)
            add_torus(f"gd_tie_{wx}_{side}", (wx + dx, 2.45, -4.76), 0.34, 0.06, m["gold"], major_seg=12, minor_seg=6, col=col)

    # Curved sky-blue presentation stage with 3 right steps
    add_box("gd_stage_base", (-0.2, 0.32, -2.85), (5.8, 0.64, 3.15), m["stage_side"], col, bevel=0.12)
    add_box("gd_stage_top", (-0.2, 0.66, -2.85), (5.9, 0.08, 3.25), m["stage"], col, bevel=0.06)
    for s in range(3):
        add_box(f"gd_step_{s}", (2.95, 0.12 + s * 0.20, -1.05 - s * 0.50), (1.15, 0.22, 0.58), m["stage_side"], col, bevel=0.03)

    # Giant orange-spotted mushrooms framing 热心蘑菇板 (sculpted lathe caps!)
    mush_cap_prof = [
        (0.26, 0.0), (1.15, 0.08), (1.22, 0.32), (0.98, 0.68), (0.55, 0.94), (0.04, 1.02),
    ]
    for side, mx, tilt in (("L", -2.55, 0.14), ("R", 2.25, -0.18)):
        add_cyl(f"gd_mstem_{side}", (mx, 2.35, -3.9), 0.26, 3.6, m["mush_stem"], verts=14, radius_top=0.20, col=col)
        add_lathe(f"gd_mcap_{side}", (mx, 4.02, -3.9), mush_cap_prof, m["mush_spot"], segs=18, col=col, rot_xyz=(0.12, 0, tilt))
    add_sign_plane("gd_mush_board", (-0.15, 3.25, -4.75), 3.65, 2.45, m["board"], col=col)
    # Golden SMC badge on lower-right corner of mushroom board
    add_cyl("gd_smc_badge", (1.28, 2.15, -4.64), 0.44, 0.12, m["gold"], verts=16, col=col, rot_xyz=(math.pi / 2.0, 0, 0))
    add_sign_plane("gd_medal_sign", (4.20, 3.70, -4.54), 2.05, 1.05, m["medal"], col=col)

    # 向导小桌 ('?') podium on stage edge!
    add_cyl("gd_podium", (1.65, 1.06, -1.95), 0.52, 0.72, m["cream"], verts=16, col=col)
    add_cyl("gd_pod_top", (1.65, 1.46, -1.95), 0.60, 0.14, m["stage"], verts=16, col=col)
    add_torus("gd_pod_band", (1.65, 1.46, -1.95), 0.60, 0.05, m["mush_y"], major_seg=18, minor_seg=6, col=col)
    add_sign_plane("gd_pod_label", (1.65, 1.06, -1.41), 0.92, 0.34, m["pod_sign"], col=col)
    add_box("gd_pod_qcard", (1.88, 1.72, -1.95), (0.34, 0.38, 0.08), m["cream"], col, bevel=0.02)
    add_sphere("gd_pod_qmark", (1.88, 1.75, -1.90), 0.10, m["red_acc"], segs=8, rings=6, col=col)

    # 2 rows of 11 yellow mushroom stools facing stage
    for i in range(6):
        add_mushroom_stool(f"gd_st_f1_{i}", (-2.8 + i * 1.12, 0.0, 0.6), m["mush_y"], m["mush_o"], scale=0.88, col=col)
    for i in range(5):
        add_mushroom_stool(f"gd_st_f2_{i}", (-2.2 + i * 1.12, 0.0, 2.0), m["mush_y"], m["mush_o"], scale=0.88, col=col)

    # Detailed left wooden bookcase with glass doors, colorful books & arched top emblem (replaces plain box!)
    add_box("gd_bc_body", (-6.25, 2.25, -2.5), (1.05, 4.5, 2.65), m["wood"], col, bevel=0.05)
    add_box("gd_bc_top", (-6.22, 4.58, -2.5), (1.22, 0.24, 2.82), m["wood_d"], col, bevel=0.04)
    # Lower cabinet doors with golden knobs
    add_box("gd_bc_low", (-5.70, 0.85, -2.5), (0.10, 1.45, 2.35), m["mush_y"], col, bevel=0.03)
    add_sphere("gd_bc_k1", (-5.62, 0.88, -2.65), 0.08, m["wood_d"], segs=8, rings=6, col=col)
    add_sphere("gd_bc_k2", (-5.62, 0.88, -2.35), 0.08, m["wood_d"], segs=8, rings=6, col=col)
    # Middle open shelf with colorful books!
    add_box("gd_bc_shelf", (-5.78, 1.72, -2.5), (0.35, 0.10, 2.35), m["wood_d"], col)
    book_mats = [m["red_acc"], m["stage"], m["green_acc"], m["mush_y"], m["curtain"], m["blue_soft"]]
    for bi in range(8):
        bz = -3.45 + bi * 0.26
        add_box(f"gd_book_{bi}", (-5.74, 2.04, bz), (0.28, 0.56, 0.18), book_mats[bi % len(book_mats)], col, rot_xyz=(0.06 if bi == 7 else 0.0, 0, 0))
    # Upper glass-door panes
    for gz in (-3.08, -1.92):
        add_box(f"gd_glass_f_{gz}", (-5.70, 3.15, gz), (0.10, 1.42, 1.05), m["wood_d"], col, bevel=0.02)
        add_box(f"gd_glass_p_{gz}", (-5.66, 3.15, gz), (0.06, 1.24, 0.88), m["win_sky"], col)
    # Round golden top crest
    add_cyl("gd_bc_crest", (-5.68, 4.18, -2.5), 0.38, 0.10, m["gold"], verts=14, col=col, rot_xyz=(0, 0, math.pi / 2.0))

    # Plush pink curved tufted sofa
    add_box("gd_sofa_l", (-3.85, 0.52, -3.15), (2.55, 0.62, 1.2), m["sofa_pk"], col, bevel=0.24, rot_y=0.35)
    add_sphere("gd_sofa_c1", (-4.35, 0.78, -2.95), 0.52, m["sofa_pk_hi"], segs=12, rings=8, scale=(1.1, 0.45, 0.9), col=col, rot_y=0.35)
    add_sphere("gd_sofa_c2", (-3.35, 0.78, -3.32), 0.52, m["sofa_pk_hi"], segs=12, rings=8, scale=(1.1, 0.45, 0.9), col=col, rot_y=0.35)
    add_box("gd_sofa_lb", (-4.15, 1.15, -3.65), (2.55, 1.15, 0.42), m["sofa_pk"], col, bevel=0.20, rot_y=0.35)

    # Spotted giant floor mushrooms on left
    for name, mx, mz, sc in (("gd_bigm_1", -5.5, 0.6, 1.35), ("gd_bigm_2", -4.7, 1.3, 0.85), ("gd_bigm_3", -5.8, 1.55, 0.65)):
        add_cyl(f"{name}_st", (mx, 0.32 * sc, mz), 0.24 * sc, 0.64 * sc, m["mush_stem"], verts=12, radius_top=0.18 * sc, col=col)
        add_lathe(f"{name}_cp", (mx, 0.56 * sc, mz), mush_cap_prof, m["mush_spot"], segs=16, col=col, scale_xyz=(0.55 * sc, 0.50 * sc, 0.55 * sc))

    # 2 cute wheeled baby walkers on left floor (with 4 wheels & toy arch!)
    for i, wz in enumerate((0.65, 2.25)):
        add_torus(f"gd_walk_{i}", (-4.0, 0.58, wz), 0.52, 0.14, m["cream"], major_seg=18, minor_seg=8, col=col)
        add_cyl(f"gd_walk_b_{i}", (-4.0, 0.34, wz), 0.56, 0.22, m["blue_soft"], verts=16, col=col)
        # 4 little caster wheels
        for wa in (0.78, 2.35, 3.92, 5.50):
            add_sphere(f"gd_ww_{i}_{wa:.1f}", (-4.0 + math.cos(wa) * 0.48, 0.10, wz + math.sin(wa) * 0.48), 0.10, m["wheel"], segs=8, rings=6, col=col)
        # Colorful toy bead bar on front rim
        add_torus(f"gd_wtoy_{i}", (-3.52, 0.78, wz), 0.16, 0.035, m["red_acc"], major_seg=12, minor_seg=6, col=col, rot_x=math.pi / 2.0)
        add_sphere(f"gd_wbead_{i}", (-3.52, 0.94, wz), 0.07, m["mush_y"], segs=8, rings=6, col=col)

    # Cozy colorful circular woven rug directly under the 2 rows of mushroom stools!
    add_uv_disc("gd_woven_rug", (-0.05, 0.02, 1.30), 3.45, m["woven_rug"], segs=36, col=col)

    # Right curved counter for Guide Jessie + FAQ cap + blue guidebook + adorable Lamu plush with face & leaves!
    add_box("gd_counter", (4.25, 0.55, -1.5), (1.95, 1.1, 0.92), m["wood"], col, bevel=0.08)
    add_box("gd_counter_top", (4.25, 1.12, -1.5), (2.15, 0.16, 1.05), m["cream"], col, bevel=0.06)
    add_sign_plane("gd_plate_jessie", (4.25, 0.92, -0.96), 0.92, 0.38, m["plate"], col=col)
    # Upgraded Yellow Lamu Plush (cute eyes, white catchlights, rosy cheeks, smile & twin green sprout leaves!)
    lp = add_empty("gd_lamu_plush_grp", (4.32, 1.44, -1.58), col, rot_y=-0.18)
    add_sphere("gd_lamu_plush", (0.0, 0.0, 0.0), 0.28, m["mush_y"], segs=14, rings=10, scale=(1.04, 0.96, 1.0), col=col, parent=lp)
    for sx in (-0.095, 0.095):
        add_sphere(f"gd_lp_e_{sx:.3f}", (sx, 0.04, 0.24), 0.045, m["eye_black"], segs=8, rings=6, scale=(0.88, 1.18, 0.65), col=col, parent=lp)
        add_sphere(f"gd_lp_h_{sx:.3f}", (sx + 0.015, 0.065, 0.265), 0.016, m["cream"], segs=6, rings=5, col=col, parent=lp)
        add_sphere(f"gd_lp_c_{sx:.3f}", (sx * 1.55, -0.045, 0.22), 0.052, m["cheek_pink"], segs=8, rings=6, scale=(1.2, 0.72, 0.5), col=col, parent=lp)
    add_sphere("gd_lp_smile", (0.0, -0.06, 0.255), 0.038, m["red_acc"], segs=8, rings=6, scale=(1.35, 0.72, 0.48), col=col, parent=lp)
    add_cyl("gd_lp_stem", (0.0, 0.27, 0.0), 0.022, 0.12, m["green_acc"], verts=6, col=col, parent=lp)
    add_sphere("gd_lp_leaf_l", (-0.11, 0.35, 0.02), 0.12, m["green_acc"], segs=8, rings=6, scale=(1.35, 0.52, 0.42), col=col, parent=lp, rot_xyz=(0, 0, 0.48))
    add_sphere("gd_lp_leaf_r", (0.11, 0.35, 0.02), 0.12, m["leaf"], segs=8, rings=6, scale=(1.35, 0.52, 0.42), col=col, parent=lp, rot_xyz=(0, 0, -0.48))
    add_box("gd_guidebook", (4.85, 1.28, -1.38), (0.48, 0.14, 0.58), m["stage"], col, rot_y=-0.25)
    add_sphere("gd_faq_cap", (3.65, 1.32, -1.42), 0.24, m["mush_y"], segs=10, rings=8, scale=(1.2, 0.65, 1.0), col=col)

    # Upgraded Cute Blue Baby Stroller with pastel-striped arched sun-canopy, curved push-handle & soft cushion!
    st = add_empty("gd_stroller_grp", (4.0, 0.0, 2.6), col, rot_y=-0.35)
    add_box("gd_stroller", (0.0, 0.58, 0.0), (0.94, 0.48, 1.16), m["blue_soft"], col, st, bevel=0.14)
    add_box("gd_stroller_trim", (0.0, 0.80, 0.0), (0.98, 0.08, 1.20), m["cream"], col, st, bevel=0.03)
    # Soft quilted pink cushion & cute heart pillow inside pram!
    add_sphere("gd_stroller_cush", (0.0, 0.88, 0.14), 0.42, m["sofa_pk_hi"], segs=12, rings=8, scale=(0.92, 0.42, 0.96), col=col, parent=st)
    add_sphere("gd_stroller_pillow", (0.0, 1.02, -0.22), 0.28, m["cream"], segs=10, rings=8, scale=(1.15, 0.58, 0.65), col=col, parent=st)
    # Sculpted pastel-striped curved sun-canopy (custom arched half-shell with clean UVs!)
    bm_can = bmesh.new()
    uv_can = bm_can.loops.layers.uv.new("UVMap")
    can_segs = 12
    c_l, c_r = [], []
    hw_c = 0.49
    for ci in range(can_segs + 1):
        u = ci / float(can_segs)
        ang = math.pi * 0.78 * u  # sweeps warmly over baby pillow!
        lz = -0.14 - math.cos(ang) * 0.56
        ly = 0.82 + math.sin(ang) * 0.66
        c_l.append(bm_can.verts.new((-hw_c, -lz, ly)))
        c_r.append(bm_can.verts.new((hw_c, -lz, ly)))
    for ci in range(can_segs):
        v0, v1 = ci / float(can_segs), (ci + 1) / float(can_segs)
        f = bm_can.faces.new((c_l[ci], c_r[ci], c_r[ci + 1], c_l[ci + 1]))
        f.loops[0][uv_can].uv = (0.0, v0)
        f.loops[1][uv_can].uv = (1.0, v0)
        f.loops[2][uv_can].uv = (1.0, v1)
        f.loops[3][uv_can].uv = (0.0, v1)
    bmesh.ops.solidify(bm_can, geom=list(bm_can.faces), thickness=0.05)
    bmesh.ops.recalc_face_normals(bm_can, faces=bm_can.faces)
    m_can = bpy.data.meshes.new("gd_stroller_canopy")
    bm_can.to_mesh(m_can)
    bm_can.free()
    _apply_common(bpy.data.objects.new("gd_stroller_canopy", m_can), "gd_stroller_canopy", m["canopy"], col, st, smooth=True)
    # 4 spoked stroller wheels with cream hubcaps
    for wx in (-0.49, 0.49):
        for wz in (-0.42, 0.42):
            add_cyl(f"gd_stw_{wx}_{wz}", (wx, 0.22, wz), 0.22, 0.08, m["wheel"], verts=14, col=col, parent=st, rot_xyz=(0, 0, math.pi / 2.0))
            add_cyl(f"gd_sthub_{wx}_{wz}", (wx, 0.22, wz), 0.11, 0.10, m["cream"], verts=10, col=col, parent=st, rot_xyz=(0, 0, math.pi / 2.0))
    # Graceful curved push handlebar sweeping up behind canopy
    for sx in (-0.43, 0.43):
        add_box(f"gd_st_h1_{sx:.2f}", (sx, 1.02, -0.66), (0.06, 0.48, 0.06), m["cream"], col, st, rot_xyz=(-0.48, 0, 0), bevel=0.01)
        add_box(f"gd_st_h2_{sx:.2f}", (sx, 1.36, -0.82), (0.06, 0.36, 0.06), m["cream"], col, st, rot_xyz=(-0.15, 0, 0), bevel=0.01)
    add_cyl("gd_st_hbar", (0.0, 1.52, -0.86), 0.055, 0.94, m["sofa_pk"], verts=10, col=col, parent=st, rot_xyz=(0, 0, math.pi / 2.0))

    # Multi-pane glass exit door on right wall + cream rug
    add_arch_door("gd_exit_door", (6.72, 0.0, 1.2), 2.15, 3.2, m["wood"], m["win_sky"], m["gold"], col, rot_y=-math.pi / 2.0)
    for py in (0.75, 1.35, 1.95, 2.55):
        add_box(f"gd_ed_mh_{py}", (6.64, py, 1.2), (0.06, 0.07, 1.85), m["wood_d"], col)
    add_floor_plane("gd_exit_rug", (5.65, 0.03, 1.2), 1.65, 3.1, m["cream"], col)

    # Small plant table front-right with leafy plant
    add_cyl("gd_ptab_leg", (5.45, 0.42, 3.65), 0.16, 0.84, m["wood_d"], verts=12, col=col)
    add_cyl("gd_ptab", (5.45, 0.88, 3.65), 0.62, 0.12, m["wood"], verts=16, col=col)
    add_cyl("gd_ppot", (5.45, 1.12, 3.65), 0.22, 0.36, m["cream"], verts=12, radius_top=0.26, col=col)
    add_leaf_cluster("gd_plant", (5.45, 1.48, 3.65), 14, (0.36, 0.32, 0.36), 0.28, m["leaf"], col=col, seed=66)

    # Yellow twin mushroom wall sconces
    for sx, sz in ((-6.68, -2.5), (-6.68, 2.2), (6.68, -2.2)):
        add_sphere(f"gd_sconce_a_{sx}_{sz}", (sx, 3.55, sz - 0.18), 0.32, m["mush_y"], segs=10, rings=8, scale=(0.55, 1.15, 0.85), col=col)
        add_sphere(f"gd_sconce_b_{sx}_{sz}", (sx, 3.38, sz + 0.18), 0.26, m["mush_y"], segs=10, rings=8, scale=(0.55, 1.05, 0.80), col=col)

    # === v3 GUIDE HOUSE ATMOSPHERE: HIGH OVERHEAD BUNTING FAIRY LIGHTS, SCULPTED CLOUD CEILING LIGHTS & BASEBOARDS ===
    add_box("gd_base_b", (0, 0.12, -4.94), (14.2, 0.24, 0.14), m["cream"], col)
    add_box("gd_base_l", (-6.84, 0.12, 0.3), (0.14, 0.24, 11.4), m["cream"], col)
    add_box("gd_base_r", (6.84, 0.12, 0.3), (0.14, 0.24, 11.4), m["cream"], col)
    bunt_mats = [m["sofa_pk"], m["mush_y"], m["blue_soft"], m["green_acc"], m["curtain"]]
    # Raised gracefully so 热心蘑菇板 & 文明勋章兑换处 stay 100% clear!
    add_bunting_garland(
        "gd_bunting_1", (-6.82, 5.95, -1.85), (6.82, 5.95, -0.55),
        sag=0.45, flag_count=16, cable_mat=m["cream"], flag_mats=bunt_mats,
        flag_w=0.36, flag_h=0.42, col=col, add_bulbs=True, bulb_mat=m["lamp_glow"],
    )
    add_bunting_garland(
        "gd_bunting_2", (-6.82, 5.90, 0.95), (6.82, 5.90, 1.95),
        sag=0.42, flag_count=16, cable_mat=m["cream"], flag_mats=bunt_mats,
        flag_w=0.36, flag_h=0.42, col=col, add_bulbs=True, bulb_mat=m["lamp_glow"],
    )
    # 2 Adorable puffy sculpted warm-glowing cloud ceiling lights (tucked cleanly high!)
    for ci, (cx, cz) in enumerate(((-3.45, 0.55), (3.45, 0.55))):
        clg = add_empty(f"gd_cloud_light_{ci}", (cx, 5.65, cz), col)
        add_cyl(f"gd_cl_cord_{ci}", (0, 0.45, 0), 0.03, 0.85, m["cream"], verts=6, col=col, parent=clg)
        add_sphere(f"gd_cl_a_{ci}", (0.0, 0.0, 0.0), 0.46, m["cloud_glow"], segs=12, rings=8, scale=(1.35, 0.72, 0.82), col=col, parent=clg)
        add_sphere(f"gd_cl_b_{ci}", (-0.42, -0.06, 0.04), 0.34, m["cloud_glow"], segs=10, rings=8, scale=(1.15, 0.70, 0.78), col=col, parent=clg)
        add_sphere(f"gd_cl_c_{ci}", (0.42, -0.05, -0.03), 0.36, m["cloud_glow"], segs=10, rings=8, scale=(1.15, 0.70, 0.78), col=col, parent=clg)

    merge_static_by_material(col)

    setup_world_sky((0.36, 0.30, 0.44), strength=0.60)
    add_area_light("GuideKey", (0, 6.4, 4.0), (0, 0.9, -1.2), energy=390.0, color=(1.0, 0.95, 0.88), size=9.0)

    setup_cycles_render(960, 560, samples=24)
    add_camera("CamGuideInt", (0.0, 6.2, 11.0), (0.0, 1.5, -1.0), lens=28.0)
    save_blend("guide_interior.blend")
    export_glb("guide_interior.glb")
    render_to("guide_interior.png")


def main():
    build_church_interior()
    build_police_interior()
    build_press_interior()
    build_guide_interior()


if __name__ == "__main__":
    main()
