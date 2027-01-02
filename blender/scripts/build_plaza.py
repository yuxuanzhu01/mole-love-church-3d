#!/usr/bin/env python3
"""Build v4 Seamless Open-World 3D Mole's World 爱心教堂广场 (2-5.webp + 4 Hollow Furnished Interiors).

v4 Architectural Overhaul:
- All 4 enterable buildings (Police, Press 2F, Guide House, Heart Church) are REAL HOLLOW,
  FULLY FURNISHED 3D ROOMS integrated directly into plaza.glb!
- Genuine solid-wall cutouts (NEVER opaque boxes behind windows or doors!) with clear see-through
  windows (`GlassWindowClear`, alpha=0.22) and translucent Cathedral stained glass (`alpha=0.62`).
- Real hinged swinging 3D doors pivoted cleanly on their hinge edges:
    `anim_door_police`, `anim_door_press`, `anim_door_guide_L/R`, `anim_door_church_L/R`
- Named roof/ceiling cutaway groups (`cutaway_police`, `cutaway_press`, `cutaway_guide`, `cutaway_church`)
  so Three.js smoothly fades out ONLY roofs/spires when Mole walks indoors.
- Expanded walkable Arched Timber-and-Stone Bridge (`x in [17.8, 23.6], z in [-0.2, 2.8]`)
  over animated flowing river (`anim_river_water`) with river rocks, reeds, lily pads & Castle signpost.
- Named clickable interactive props (`interact_*`) & dusk/night lantern bulbs (`lamp_bulb_*`).

Saves:
  blender/scenes/love_church_plaza.blend
  exports/plaza.glb
  renders/plaza_v4_beauty.png
  renders/plaza_v4_bridge_church.png
  renders/plaza_v4_cutaway_interiors.png
  renders/plaza_v4_inside_looking_out.png
"""
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_bpy import (
    clear_scene, get_or_create_collection, make_mat, _apply_common, t2b,
    add_empty, add_box, add_cyl, add_sphere, add_torus, add_sign_plane,
    add_floor_plane, add_arch_door, add_cross_3d, add_star_3d, add_heart_3d,
    add_mushroom_stool, add_tree, add_lathe, add_curved_banner, add_ribbon_bow,
    add_leaf_cluster, add_arch_molding,
    add_uv_disc, add_stone_balustrade, add_streetlamp, add_park_bench,
    add_flower_planter, add_bunting_garland, add_sunbeam_shaft,
    add_wall_z, add_wall_x, add_clear_window, add_hinged_door,
    merge_static_by_material,
    add_camera, add_sun, add_area_light,
    setup_world_sky, setup_cycles_render, render_to, save_blend, export_glb,
)


def make_materials():
    m = {}
    # Exterior plaza & architecture (Next-Gen Miniature PBR with Normal + Roughness maps!)
    m["cobble"] = make_mat(
        "PlazaCobble", (0.93, 0.85, 0.72), roughness=0.82,
        texture_path="cobble_plaza.png", normal_path="cobble_plaza_normal.png", roughness_path="cobble_plaza_rough.png",
        normal_strength=0.85, uv_scale=(9, 6),
    )
    m["cobble_terrace"] = make_mat(
        "TerraceCobble", (0.94, 0.87, 0.74), roughness=0.82,
        texture_path="cobble_plaza.png", normal_path="cobble_plaza_normal.png", roughness_path="cobble_plaza_rough.png",
        normal_strength=0.82, uv_scale=(6, 3),
    )
    m["medallion"] = make_mat("PlazaMedallion", (0.95, 0.90, 0.78), roughness=0.68, texture_path="plaza_medallion.png", repeat=False)
    m["grass"] = make_mat("GrassBright", (0.38, 0.74, 0.28), roughness=0.88)
    m["grass_dark"] = make_mat("GrassHedge", (0.24, 0.56, 0.20), roughness=0.85)
    m["grass_hill"] = make_mat("HillOlive", (0.48, 0.70, 0.34), roughness=0.92)
    m["grass_pine"] = make_mat("PineGreen", (0.18, 0.48, 0.24), roughness=0.86)
    m["stone_light"] = make_mat(
        "StoneLight", (0.78, 0.77, 0.73), roughness=0.76,
        normal_path="stucco_plaster_normal.png", roughness_path="stucco_plaster_rough.png",
        normal_strength=0.38, uv_scale=(3.0, 3.0),
    )
    m["stone_cream"] = make_mat(
        "BalustradeCream", (0.95, 0.93, 0.88), roughness=0.62,
        normal_path="stucco_plaster_normal.png", roughness_path="stucco_plaster_rough.png",
        normal_strength=0.32, uv_scale=(2.5, 2.5),
    )
    m["stone_cap"] = make_mat("BalustradeCap", (0.98, 0.96, 0.92), roughness=0.52)
    m["stone_mid"] = make_mat("StoneMid", (0.58, 0.61, 0.64), roughness=0.78)
    m["stone_blocks"] = make_mat(
        "WallStoneBlocks", (0.62, 0.68, 0.76), roughness=0.76,
        texture_path="wall_stone_blocks.png", normal_path="wall_stone_blocks_normal.png", roughness_path="wall_stone_blocks_rough.png",
        normal_strength=0.90, uv_scale=(2.2, 2.0),
    )
    m["stucco_white"] = make_mat(
        "StuccoWhite", (0.96, 0.95, 0.92), roughness=0.72,
        normal_path="stucco_plaster_normal.png", roughness_path="stucco_plaster_rough.png",
        normal_strength=0.40, uv_scale=(4.0, 4.0),
    )
    m["wall_cream"] = make_mat(
        "WallCream", (0.95, 0.89, 0.76), roughness=0.74,
        normal_path="stucco_plaster_normal.png", roughness_path="stucco_plaster_rough.png",
        normal_strength=0.40, uv_scale=(4.0, 4.0),
    )
    m["wall_tan"] = make_mat(
        "WallTan", (0.86, 0.68, 0.42), roughness=0.74,
        normal_path="stucco_plaster_normal.png", roughness_path="stucco_plaster_rough.png",
        normal_strength=0.42, uv_scale=(4.0, 4.0),
    )
    m["marble_gold"] = make_mat("BankMarbleGold", (0.96, 0.90, 0.74), roughness=0.42)
    m["wood_warm"] = make_mat("WoodWarm", (0.68, 0.42, 0.20), roughness=0.68)
    m["wood_light"] = make_mat("WoodLight", (0.82, 0.58, 0.30), roughness=0.66)
    m["wood_dark"] = make_mat("WoodDark", (0.42, 0.24, 0.12), roughness=0.72)
    m["trunk"] = make_mat("TreeTrunk", (0.46, 0.28, 0.14), roughness=0.86)
    m["leaf1"] = make_mat("LeafBright", (0.28, 0.70, 0.22), roughness=0.74)
    m["leaf2"] = make_mat("LeafWarm", (0.42, 0.78, 0.26), roughness=0.74)
    m["roof_blue"] = make_mat("RoofBlue", (0.20, 0.49, 0.82), roughness=0.52)
    m["roof_blue_shingle"] = make_mat(
        "RoofBlueShingle", (0.24, 0.54, 0.86), roughness=0.52,
        texture_path="roof_shingles_blue.png", normal_path="roof_shingles_blue_normal.png", roughness_path="roof_shingles_blue_rough.png",
        normal_strength=0.92, uv_scale=(3.5, 2.2),
    )
    m["roof_blue_l"] = make_mat("RoofBlueLight", (0.34, 0.64, 0.92), roughness=0.52)
    m["roof_green"] = make_mat("RoofChurchGreen", (0.16, 0.64, 0.30), roughness=0.55)
    m["roof_green_shingle"] = make_mat(
        "RoofGreenShingle", (0.20, 0.68, 0.32), roughness=0.52,
        texture_path="roof_shingles_green.png", normal_path="roof_shingles_green_normal.png", roughness_path="roof_shingles_green_rough.png",
        normal_strength=0.92, uv_scale=(3.0, 2.0),
    )
    m["roof_red"] = make_mat("RoofApseRed", (0.80, 0.24, 0.20), roughness=0.54)
    m["roof_red_shingle"] = make_mat(
        "RoofRedShingle", (0.84, 0.30, 0.22), roughness=0.50,
        texture_path="roof_shingles_red.png", normal_path="roof_shingles_red_normal.png", roughness_path="roof_shingles_red_rough.png",
        normal_strength=0.92, uv_scale=(3.2, 2.2),
    )
    m["roof_tan"] = make_mat("RoofGuideTan", (0.88, 0.58, 0.20), roughness=0.52)
    m["gold"] = make_mat("GoldShiny", (0.98, 0.78, 0.20), roughness=0.25, metallic=0.82)
    m["silver"] = make_mat("SilverMetal", (0.82, 0.86, 0.90), roughness=0.30, metallic=0.78)
    m["red_bold"] = make_mat("RedBold", (0.88, 0.18, 0.22), roughness=0.45)
    m["pink_bow"] = make_mat("PinkBow", (0.94, 0.34, 0.42), roughness=0.46)
    m["cheek_pink"] = make_mat("BlushPink", (0.98, 0.54, 0.64), roughness=0.55)
    m["eye_black"] = make_mat("CartoonEyeBlack", (0.06, 0.06, 0.08), roughness=0.14)
    m["carpet_red"] = make_mat("CarpetRed", (0.80, 0.16, 0.20), roughness=0.85)
    m["sky_rail"] = make_mat("SkyBlueRail", (0.26, 0.66, 0.92), roughness=0.42, metallic=0.2)
    m["water"] = make_mat("PoolWater", (0.16, 0.64, 0.94), roughness=0.14, specular=0.85, alpha=0.84)
    m["river_water"] = make_mat("RiverWater", (0.18, 0.68, 0.96), roughness=0.12, specular=0.90, alpha=0.88)
    m["river_bed"] = make_mat("RiverBed", (0.14, 0.42, 0.60), roughness=0.88)
    m["fountain_water"] = make_mat("FountainWater", (0.72, 0.94, 1.0), roughness=0.12, emission=(0.72, 0.94, 1.0), emission_strength=0.38, alpha=0.68)
    m["water_ripple"] = make_mat("WaterRipple", (0.92, 0.98, 1.0), roughness=0.16, emission=(0.90, 0.97, 1.0), emission_strength=0.35, alpha=0.62)

    # Real transparent see-through windows & translucent stained glass!
    m["glass_clear"] = make_mat("GlassWindowClear", (0.76, 0.92, 1.0), roughness=0.06, specular=0.95, alpha=0.22)
    m["sg_side_trans"] = make_mat(
        "StainedGlassTranslucent", (1.0, 1.0, 1.0), roughness=0.14, specular=0.85,
        emission=(1.0, 1.0, 1.0), emission_strength=0.42, alpha=0.62,
        texture_path="stained_glass_side.png", repeat=False,
    )
    m["sg_center_trans"] = make_mat(
        "StainedGlassCenterTranslucent", (1.0, 1.0, 1.0), roughness=0.14, specular=0.85,
        emission=(1.0, 1.0, 1.0), emission_strength=0.52, alpha=0.62,
        texture_path="stained_glass_center.png", repeat=False,
    )
    m["tower_lancet"] = make_mat(
        "TowerLancetTranslucent", (1.0, 1.0, 1.0), roughness=0.14, specular=0.88,
        emission=(1.0, 1.0, 1.0), emission_strength=0.30, alpha=0.50,
        texture_path="tower_lancet_glass.png", repeat=False,
    )

    m["glass_cyan"] = make_mat("BankGlassCyan", (0.50, 0.86, 0.92), roughness=0.20, metallic=0.15)
    m["window_blue"] = make_mat("WindowBlue", (0.48, 0.80, 0.98), roughness=0.22, emission=(0.55, 0.84, 1.0), emission_strength=0.35)
    m["bottle_blue"] = make_mat("BottleBlue", (0.30, 0.76, 1.0), roughness=0.16, emission=(0.3, 0.7, 1.0), emission_strength=0.45, alpha=0.82)
    m["bottle_pink"] = make_mat("BottlePink", (1.0, 0.48, 0.76), roughness=0.16, emission=(1.0, 0.48, 0.76), emission_strength=0.45, alpha=0.82)
    m["lamu_yellow"] = make_mat("LamuYellow", (1.0, 0.82, 0.18), roughness=0.38)
    m["pumpkin"] = make_mat("PumpkinOrange", (0.96, 0.46, 0.10), roughness=0.48)
    m["purple_mat"] = make_mat("PawMatPurple", (0.62, 0.42, 0.82), roughness=0.85)
    m["mask_blue"] = make_mat("StatueMaskBlue", (0.12, 0.56, 0.92), roughness=0.38)
    m["lamp_glow"] = make_mat("LampGlow", (1.0, 0.93, 0.66), roughness=0.2, emission=(1.0, 0.90, 0.55), emission_strength=1.9)
    m["lamp_blue"] = make_mat("PoliceLampBlue", (0.34, 0.78, 1.0), roughness=0.2, emission=(0.30, 0.76, 1.0), emission_strength=1.6)
    m["lamp_dark"] = make_mat("LampPostDark", (0.24, 0.27, 0.32), roughness=0.45, metallic=0.55)
    m["cloud"] = make_mat("CloudWhite", (0.98, 0.99, 1.0), roughness=0.95, emission=(0.95, 0.98, 1.0), emission_strength=0.18)
    m["mountain_snow"] = make_mat("MountainSnow", (0.94, 0.97, 1.0), roughness=0.86)
    m["mountain_rock"] = make_mat("MountainRock", (0.54, 0.66, 0.80), roughness=0.90)
    m["mountain_mid"] = make_mat("MountainMidRidge", (0.44, 0.62, 0.68), roughness=0.92)
    m["castle_gold"] = make_mat("CastleGold", (0.94, 0.86, 0.64), roughness=0.66)
    m["star_r"] = make_mat("StarRed", (0.98, 0.28, 0.32), roughness=0.3, emission=(0.98, 0.28, 0.32), emission_strength=0.6)
    m["star_b"] = make_mat("StarBlue", (0.22, 0.72, 1.0), roughness=0.3, emission=(0.22, 0.72, 1.0), emission_strength=0.6)
    m["star_g"] = make_mat("StarGreen", (0.30, 0.92, 0.42), roughness=0.3, emission=(0.30, 0.92, 0.42), emission_strength=0.6)
    m["star_y"] = make_mat("StarYellow", (1.0, 0.86, 0.16), roughness=0.3, emission=(1.0, 0.86, 0.16), emission_strength=0.6)
    m["stripe_yellow"] = make_mat("StripeYellow", (0.98, 0.78, 0.18), roughness=0.5)
    m["green_pill"] = make_mat("ClinicGreen", (0.24, 0.72, 0.34), roughness=0.45)
    m["belfry_dark"] = make_mat("BelfryShadow", (0.36, 0.40, 0.46), roughness=0.88)

    # Festival bunting flag colors
    m["flag_r"] = make_mat("FlagRed", (0.94, 0.26, 0.32), roughness=0.55)
    m["flag_y"] = make_mat("FlagYellow", (1.0, 0.82, 0.20), roughness=0.55)
    m["flag_b"] = make_mat("FlagBlue", (0.26, 0.70, 0.98), roughness=0.55)
    m["flag_p"] = make_mat("FlagPink", (0.98, 0.48, 0.72), roughness=0.55)
    m["flag_g"] = make_mat("FlagMint", (0.34, 0.82, 0.46), roughness=0.55)

    # Exterior signage textures
    m["sig_rescue"] = make_mat("SignRescue", texture_path="sign_rescue.png", roughness=0.45, repeat=False)
    m["sig_bank"] = make_mat("SignBank", texture_path="sign_bank.png", roughness=0.45, repeat=False)
    m["sig_police"] = make_mat("SignPoliceCrest", texture_path="sign_police_crest.png", roughness=0.40, repeat=False)
    m["sig_report"] = make_mat("SignNewReport", texture_path="sign_new_report.png", roughness=0.55, repeat=False)
    m["sig_moly"] = make_mat("SignMoly", texture_path="sign_moly.png", roughness=0.55, repeat=False)
    m["sig_farm"] = make_mat("SignFarm", texture_path="sign_farm.png", roughness=0.60, repeat=False)
    m["sig_castle"] = make_mat("SignCastle", texture_path="sign_castle.png", roughness=0.60, repeat=False)
    m["sig_pumpkin"] = make_mat("SignPumpkin", texture_path="sign_pumpkin.png", roughness=0.55, repeat=False)

    # === INTERIOR MATERIALS (all 4 furnished rooms!) ===
    # Police Interior
    m["pol_floor"] = make_mat("PolFloor", texture_path="wood_planks_police.png", roughness=0.62, uv_scale=(2.6, 3.2))
    m["pol_wall"] = make_mat("PolWall", (0.95, 0.89, 0.74), roughness=0.76)
    m["pol_sofa"] = make_mat("PolSofaBlue", (0.14, 0.44, 0.80), roughness=0.66)
    m["pol_sofa_hi"] = make_mat("PolSofaBlueHi", (0.22, 0.56, 0.92), roughness=0.64)
    m["pol_cab"] = make_mat("PolCabGreen", (0.36, 0.68, 0.38), roughness=0.58)
    m["pol_cab_d"] = make_mat("PolCabGreenDark", (0.24, 0.52, 0.28), roughness=0.60)
    m["pol_rug_p"] = make_mat("PolRugPurple", (0.38, 0.28, 0.64), roughness=0.88)
    m["pol_lamp_g"] = make_mat("BankerLampGreen", (0.14, 0.74, 0.32), roughness=0.28, emission=(0.18, 0.85, 0.38), emission_strength=0.75)
    m["pol_lamp_c"] = make_mat("BoardLampCyan", (0.38, 0.88, 0.98), roughness=0.2, emission=(0.38, 0.88, 0.98), emission_strength=1.2)
    m["pol_ledger"] = make_mat("LedgerBlack", (0.16, 0.18, 0.22), roughness=0.52)
    m["pol_cap"] = make_mat("PoliceCap", (0.18, 0.32, 0.56), roughness=0.55)
    m["pol_board"] = make_mat("SignPolBoard", texture_path="sign_police_board.png", roughness=0.55, repeat=False)
    m["pol_port"] = make_mat("SignPolPort", texture_path="sign_police_portrait.png", roughness=0.50, repeat=False)
    m["pol_emb"] = make_mat("SignPolEmb", texture_path="sign_police_emblem.png", roughness=0.45, repeat=False)
    m["pol_cert"] = make_mat("SignPolCert", texture_path="sign_police_cert.png", roughness=0.55, repeat=False)
    m["mat_smc"] = make_mat("MatSMC", texture_path="mat_smc.png", roughness=0.85, repeat=False)
    m["plate_aier"] = make_mat("PlateAier", texture_path="plate_aier.png", roughness=0.45, repeat=False)
    m["patrol_map"] = make_mat("SignPatrolMap", texture_path="sign_patrol_map.png", roughness=0.55, repeat=False)

    # Press Interior
    m["pr_floor"] = make_mat("PressFloor", texture_path="wood_planks_press.png", roughness=0.66, uv_scale=(2.6, 3.0))
    m["pr_wall"] = make_mat("PressWall", (0.86, 0.72, 0.50), roughness=0.78)
    m["pr_sofa"] = make_mat("PressSofaBrown", (0.68, 0.36, 0.18), roughness=0.62)
    m["pr_archive"] = make_mat("PressArchive", (0.52, 0.74, 0.56), roughness=0.62)
    m["pr_rug_pk"] = make_mat("PressRugPink", (0.94, 0.58, 0.74), roughness=0.88)
    m["pr_paper"] = make_mat("NewsWhite", (0.96, 0.94, 0.88), roughness=0.84)
    m["pr_pizza"] = make_mat("PizzaCheese", (0.98, 0.74, 0.22), roughness=0.55)
    m["pr_cup"] = make_mat("CupPink", (0.92, 0.42, 0.64), roughness=0.45)
    m["pr_ink"] = make_mat("InkDark", (0.12, 0.18, 0.34), roughness=0.25)
    m["pr_burlap"] = make_mat("MailBurlap", (0.78, 0.66, 0.42), roughness=0.92)
    m["pr_enamel"] = make_mat("NewsPendantGreen", (0.18, 0.56, 0.38), roughness=0.32)
    m["pr_reporter"] = make_mat("SignReporter", texture_path="sign_mole_reporter.png", roughness=0.48, repeat=False)
    m["pr_growth"] = make_mat("SignGrowth", texture_path="sign_press_growth.png", roughness=0.55, repeat=False)
    m["pr_drawers"] = make_mat("SignDrawers", texture_path="sign_archive_drawers.png", roughness=0.55, repeat=False)
    m["mat_new"] = make_mat("MatNEW", texture_path="mat_new.png", roughness=0.88, repeat=False)
    m["plate_tutu"] = make_mat("PlateTutu", texture_path="plate_tutu.png", roughness=0.45, repeat=False)
    m["news_front"] = make_mat("NewsFrontPage", texture_path="news_frontpage.png", roughness=0.72, repeat=False)
    m["news_cover2"] = make_mat("NewsCover2", texture_path="news_cover_2.png", roughness=0.58, repeat=False)

    # Guide House Interior
    m["gd_floor"] = make_mat("GuideFloor", texture_path="wood_planks_guide.png", roughness=0.62, uv_scale=(2.6, 3.2))
    m["gd_wall"] = make_mat("GuideLavender", (0.72, 0.60, 0.82), roughness=0.78)
    m["gd_stage"] = make_mat("GuideStageBlue", (0.24, 0.62, 0.88), roughness=0.52)
    m["gd_curtain"] = make_mat("GuideMagenta", (0.82, 0.24, 0.60), roughness=0.72)
    m["gd_mush_spot"] = make_mat("MushSpotted", (0.94, 0.46, 0.14), roughness=0.50, texture_path="mush_spots_orange.png", uv_scale=(2.0, 1.5))
    m["gd_mush_o"] = make_mat("MushOrange", (0.94, 0.44, 0.14), roughness=0.52)
    m["gd_mush_stem"] = make_mat("MushStem", (0.94, 0.82, 0.64), roughness=0.68)
    m["gd_sofa_pk"] = make_mat("GuideSofaPink", (0.94, 0.42, 0.74), roughness=0.62)
    m["gd_sofa_hi"] = make_mat("GuideSofaPinkHi", (0.98, 0.56, 0.82), roughness=0.60)
    m["gd_blue_soft"] = make_mat("WalkerBlue", (0.34, 0.68, 0.92), roughness=0.48)
    m["gd_board"] = make_mat("SignMushBoard", texture_path="sign_mushroom_board.png", roughness=0.50, repeat=False)
    m["gd_medal"] = make_mat("SignMedal", texture_path="sign_medal_exchange.png", roughness=0.50, repeat=False)
    m["plate_jessie"] = make_mat("PlateJessie", texture_path="plate_jessie.png", roughness=0.45, repeat=False)
    m["gd_pod_sign"] = make_mat("SignGuidePod", texture_path="sign_guide_podium.png", roughness=0.45, repeat=False)
    m["gd_rug"] = make_mat("GuideWovenRug", texture_path="guide_rug.png", roughness=0.86, repeat=False)
    m["gd_canopy"] = make_mat("StrollerCanopy", texture_path="stroller_canopy.png", roughness=0.58, repeat=False)
    m["gd_cloud_glow"] = make_mat("CloudLightGlow", (1.0, 0.96, 0.84), roughness=0.55, emission=(1.0, 0.94, 0.72), emission_strength=0.45)

    # Heart Church Interior
    m["ch_tile"] = make_mat("ChurchTile", (0.93, 0.92, 0.87), roughness=0.45, texture_path="church_tiles.png", uv_scale=(3.5, 4.5))
    m["ch_carpet"] = make_mat("ChurchCarpet", (0.76, 0.14, 0.18), roughness=0.86, texture_path="church_carpet.png", repeat=False)
    m["ch_crimson"] = make_mat("CrimsonPlain", (0.74, 0.14, 0.18), roughness=0.88)
    m["ch_wall"] = make_mat("ChurchWall", (0.94, 0.91, 0.85), roughness=0.72)
    m["ch_pew"] = make_mat("PewWood", (0.58, 0.34, 0.16), roughness=0.58)
    m["ch_marble"] = make_mat("AltarMarble", (0.96, 0.94, 0.88), roughness=0.35)
    m["ch_lamu_med"] = make_mat("ChurchLamuMed", texture_path="church_lamu_medallion.png", roughness=0.35, repeat=False)
    m["ch_sunbeam"] = make_mat("SunbeamGlow", (1.0, 0.92, 0.58), roughness=1.0, specular=0.0, emission=(1.0, 0.90, 0.50), emission_strength=0.45, alpha=0.20)
    m["ch_wax"] = make_mat("CandleWax", (0.98, 0.95, 0.86), roughness=0.55)
    return m


def add_gable_prism(name, pos, width, height, depth, mat, col=None, parent=None):
    bm = bmesh.new()
    hw, hd = width * 0.5, depth * 0.5
    f0 = bm.verts.new((-hw, -hd, 0.0))
    f1 = bm.verts.new((hw, -hd, 0.0))
    f2 = bm.verts.new((0.0, -hd, height))
    b0 = bm.verts.new((-hw, hd, 0.0))
    b1 = bm.verts.new((hw, hd, 0.0))
    b2 = bm.verts.new((0.0, hd, height))
    bm.faces.new((f0, f1, f2))
    bm.faces.new((b1, b0, b2))
    bm.faces.new((f0, b0, b1, f1))
    bm.faces.new((f1, b1, b2, f2))
    bm.faces.new((f2, b2, b0, f0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    return _apply_common(obj, name, mat, col, parent, smooth=False)


def add_curved_shingle_roof(name, pos, length, radius, arch_scale, mat, segs=14, col=None, parent=None):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hl = length * 0.5
    left_v, right_v = [], []
    for i in range(segs + 1):
        u = i / float(segs)
        ang = math.pi * (1.0 - u)
        by = -math.cos(ang) * radius
        bz = math.sin(ang) * radius * arch_scale
        left_v.append(bm.verts.new((-hl, by, bz)))
        right_v.append(bm.verts.new((hl, by, bz)))
    for i in range(segs):
        v0 = i / float(segs)
        v1 = (i + 1) / float(segs)
        f = bm.faces.new((left_v[i], right_v[i], right_v[i + 1], left_v[i + 1]))
        f.loops[0][uv_layer].uv = (0.0, v0)
        f.loops[1][uv_layer].uv = (1.0, v0)
        f.loops[2][uv_layer].uv = (1.0, v1)
        f.loops[3][uv_layer].uv = (0.0, v1)
    bm.faces.new(list(reversed(left_v)))
    bm.faces.new(right_v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = t2b(*pos)
    return _apply_common(obj, name, mat, col, parent, smooth=True)


def add_alpine_peak(name, pos, base_r, height, rock_mat, snow_mat, col=None, seed=1, snow_ratio=0.58):
    rng = random.Random(seed)
    grp = add_empty(name, pos, col)
    segs = 10
    ridge_phase = [rng.uniform(0.0, math.tau) for _ in range(3)]
    bm_rock = bmesh.new()
    bm_snow = bmesh.new()

    def build_layer(bm, y_start, y_end, r_scale=1.0, jagged_base=False):
        rings = []
        steps = 4
        for ri in range(steps + 1):
            t = ri / float(steps)
            h_frac = y_start + (y_end - y_start) * t
            ring = []
            for si in range(segs):
                a = math.tau * si / segs
                ridge = (
                    0.16 * math.sin(a * 3.0 + ridge_phase[0])
                    + 0.10 * math.cos(a * 5.0 + ridge_phase[1])
                    + 0.06 * math.sin(a * 7.0 + ridge_phase[2])
                )
                rad_profile = math.pow(max(0.0, 1.0 - h_frac), 0.88)
                rr = max(0.08, base_r * rad_profile * (1.0 + ridge) * r_scale)
                yy = h_frac * height
                if jagged_base and ri == 0:
                    yy += math.sin(a * 5.0 + ridge_phase[1]) * height * 0.065
                ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, yy)))
            rings.append(ring)
        for ri in range(steps):
            for si in range(segs):
                sn = (si + 1) % segs
                bm.faces.new((rings[ri][si], rings[ri][sn], rings[ri + 1][sn], rings[ri + 1][si]))
        apex = bm.verts.new((0.0, 0.0, y_end * height + (0.25 if not jagged_base else 0.35)))
        for si in range(segs):
            sn = (si + 1) % segs
            bm.faces.new((rings[-1][si], rings[-1][sn], apex))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    build_layer(bm_rock, 0.0, 0.96, r_scale=1.0, jagged_base=False)
    m_rock = bpy.data.meshes.new(f"{name}_rock")
    bm_rock.to_mesh(m_rock)
    bm_rock.free()
    _apply_common(bpy.data.objects.new(f"{name}_rock", m_rock), f"{name}_rock", rock_mat, col, grp, smooth=False)

    build_layer(bm_snow, snow_ratio, 1.0, r_scale=1.045, jagged_base=True)
    m_snow = bpy.data.meshes.new(f"{name}_snow")
    bm_snow.to_mesh(m_snow)
    bm_snow.free()
    _apply_common(bpy.data.objects.new(f"{name}_snow", m_snow), f"{name}_snow", snow_mat, col, grp, smooth=False)
    return grp


def add_pine_tree(name, pos, trunk_mat, pine_mat, scale=1.0, col=None, parent=None):
    grp = add_empty(name, pos, col, parent)
    s = scale
    add_cyl(f"{name}_tr", (0, 0.65 * s, 0), 0.28 * s, 1.3 * s, trunk_mat, verts=7, radius_top=0.18 * s, col=col, parent=grp)
    for ti, (ty, tr, th) in enumerate(((1.55, 1.25, 1.6), (2.45, 0.96, 1.45), (3.25, 0.64, 1.25))):
        add_cyl(f"{name}_c{ti}", (0, ty * s, 0), tr * s, th * s, pine_mat, verts=8, radius_top=0.04 * s, col=col, parent=grp, smooth=False)
    return grp


def build_ground_and_terrace(m, col):
    """Unified multi-tiered courtyard ground, central radial mosaic medallion, stone steps & Mole balustrades (spacious layout)."""
    # Deep outer meadow plane below riverbed (-0.42) so river never Z-fights!
    add_floor_plane("base_meadow_deep", (2.0, -0.44, -8.0), 210, 175, m["grass_hill"], col)
    # West meadow grass surrounding plaza & behind buildings (stops cleanly before river at x = 24.25)
    add_floor_plane("west_meadow", (-12.85, -0.08, -8.0), 74.2, 150.0, m["grass_hill"], col)
    # East Castle meadow across the river (y_top=0.22, cleanly separated from landing y_top=0.28 & lawn y=0.25!)
    add_box("east_castle_meadow", (42.4, -0.11, -2.0), (25.2, 0.66, 100.0), m["grass_hill"], col)
    add_box("east_bridge_landing", (30.9, 0.14, 1.3), (2.4, 0.28, 4.4), m["cobble_terrace"], col, bevel=0.03)
    add_floor_plane("east_meadow_lawn", (35.85, 0.25, 1.3), 7.4, 18.0, m["grass"], col)

    # Main cobblestone plaza (x in [-26.2, 24.35], z in [-10.0, 14.2]) + riverfront embankment curb south of bridge!
    add_floor_plane("plaza_ground", (-0.925, 0.0, 2.1), 50.55, 24.2, m["cobble"], col)
    add_box("plaza_river_curb_s", (24.35, 0.02, 8.5), (0.36, 0.42, 11.4), m["stone_cream"], col, bevel=0.03)

    # Flush inlaid central radial mosaic medallion centered at (0.0, 0.018, 3.8), radius 3.40
    add_uv_disc("plaza_medallion", (0.0, 0.018, 3.8), 3.40, m["medallion"], segs=32, col=col)
    med_rim = add_torus("plaza_medallion_rim", (0.0, 0.014, 3.8), 3.44, 0.09, m["stone_cream"], major_seg=32, minor_seg=6, col=col)
    med_rim.scale = (1.0, 1.0, 0.24)

    # Upper-Left Terrace (y = 0.90, x in [-26.2, 7.6], z in [-20.5, -1.2])
    add_box("terrace_slab", (-9.3, 0.45, -10.85), (33.8, 0.90, 19.3), m["cobble_terrace"], col)
    # Lush grassy lawn pockets on upper-left terrace (kept clear in front of Police doorway x=-20.4 & Press stairs x=[-10.2,-7.8]!)
    add_floor_plane("terrace_grass_left", (-23.3, 0.916, -3.5), 4.6, 3.8, m["grass"], col)
    add_floor_plane("terrace_grass_mid", (-14.7, 0.916, -2.6), 6.6, 2.4, m["grass"], col)
    for i, (fx, fz) in enumerate([(-23.8, -2.2), (-22.4, -2.8), (-16.2, -2.4), (-14.2, -1.9), (-24.1, -4.1)]):
        add_sphere(f"t_flower_{i}", (fx, 0.96, fz), 0.13, m["stucco_white"], segs=7, rings=5, scale=(1, 0.4, 1), col=col)
        add_sphere(f"t_flower_c_{i}", (fx, 0.99, fz), 0.055, m["lamu_yellow"], segs=6, rings=4, col=col)

    # Wide walkable central stair span (x in [-17.4, 6.0], z in [-1.2, 0.6], 3 steps rising 0.0 -> 0.90)
    add_box("terrace_step_1", (-5.7, 0.15, 0.30), (23.4, 0.30, 0.64), m["stone_cream"], col, bevel=0.03)
    add_box("terrace_step_2", (-5.7, 0.45, -0.30), (23.4, 0.30, 0.64), m["stone_light"], col, bevel=0.03)
    add_box("terrace_step_3", (-5.7, 0.75, -0.90), (23.4, 0.30, 0.64), m["stone_cream"], col, bevel=0.03)
    for side, cx in (("L", -17.55), ("R", 6.15)):
        add_box(f"terrace_cheek_{side}", (cx, 0.42, -0.25), (0.36, 0.84, 1.85), m["stone_cream"], col, bevel=0.04)

    # Classic Mole's World stone balustrades flanking upper terrace edges
    add_stone_balustrade(
        "bal_terrace_left", (-25.2, 0.90, -1.22), (-17.45, 0.90, -1.22),
        height=0.92, mat_stone=m["stone_cream"], mat_cap=m["stone_cap"], col=col,
        end_posts=True, add_lamp_start=True, add_lamp_end=True,
        lamp_dark_mat=m["lamp_dark"], lamp_glow_mat=m["lamp_glow"],
    )
    add_stone_balustrade(
        "bal_terrace_right", (6.05, 0.90, -1.22), (7.52, 0.90, -1.22),
        height=0.92, mat_stone=m["stone_cream"], mat_cap=m["stone_cap"], col=col,
        end_posts=True, add_lamp_start=True, add_lamp_end=False,
        lamp_dark_mat=m["lamp_dark"], lamp_glow_mat=m["lamp_glow"],
    )
    # Lush grassy flower terrace pocket tucked below left balustrade
    add_box("terrace_front_bed", (-21.3, 0.22, -0.45), (7.2, 0.44, 1.35), m["stone_light"], col, bevel=0.05)
    add_box("terrace_front_grass", (-21.3, 0.46, -0.45), (6.9, 0.08, 1.15), m["grass"], col)
    for i, bx in enumerate((-23.8, -22.1, -20.4, -18.8)):
        add_leaf_cluster(f"t_front_bush_{i}", (bx, 0.62, -0.42), 10, (0.50, 0.30, 0.38), 0.28, m["leaf1"] if i % 2 == 0 else m["leaf2"], col=col, seed=101 + i)
        add_sphere(f"t_front_fl_{i}", (bx + 0.12, 0.86, -0.32), 0.11, m["pink_bow"] if i % 2 == 0 else m["lamu_yellow"], segs=7, rings=5, col=col)

    # Clean stone cheek wall between upper terrace (y=0.90) & church sanctuary (y=0.35)
    add_box("terrace_side_edge", (7.62, 0.50, -10.6), (0.30, 0.88, 18.8), m["stone_cream"], col, bevel=0.03)

    # Elevated Church Sanctuary Courtyard (y = 0.35, x in [7.6, 24.6], z in [-21.5, 2.6])
    add_box("church_courtyard", (16.1, 0.175, -9.45), (17.0, 0.35, 24.1), m["cobble_terrace"], col)
    # Smooth 2-step stair ramp centered on Church doors (z in [2.6, 3.8], x in [12.4, 22.0] rising 0.0 -> 0.35)
    add_box("sanctuary_step_1", (17.2, 0.088, 3.50), (9.6, 0.176, 0.64), m["stone_cream"], col, bevel=0.02)
    add_box("sanctuary_step_2", (17.2, 0.262, 2.90), (9.6, 0.176, 0.64), m["stone_light"], col, bevel=0.02)

    # White-stone balustrade segments framing the church courtyard front edge (leaving bridge entry x=24.2 open!)
    add_stone_balustrade(
        "bal_church_left", (7.75, 0.35, 2.60), (12.35, 0.35, 2.60),
        height=0.86, mat_stone=m["stone_cream"], mat_cap=m["stone_cap"], col=col,
        end_posts=True, add_lamp_start=False, add_lamp_end=True,
        lamp_dark_mat=m["lamp_dark"], lamp_glow_mat=m["lamp_glow"],
    )
    add_stone_balustrade(
        "bal_church_right", (22.05, 0.35, 2.60), (24.15, 0.35, 2.60),
        height=0.86, mat_stone=m["stone_cream"], mat_cap=m["stone_cap"], col=col,
        end_posts=True, add_lamp_start=True, add_lamp_end=True,
        lamp_dark_mat=m["lamp_dark"], lamp_glow_mat=m["lamp_glow"],
    )
    # East sanctuary curb ONLY north of bridge opening (z in [-21.5, -0.45]) so Mole walks freely onto bridge!
    add_box("sanctuary_river_curb_n", (24.58, 0.22, -10.975), (0.32, 0.44, 21.05), m["stone_cream"], col, bevel=0.03)

    # Festive confetti scraps around outer plaza
    conf_mats = [m["pink_bow"], m["lamu_yellow"], m["leaf1"], m["sky_rail"]]
    spots = [
        (-4.6, 3.2), (-4.2, 4.4), (-5.0, 2.6), (4.4, 4.2), (4.9, 5.1),
        (5.6, 3.4), (11.8, 4.6), (14.2, 4.2), (16.4, 4.8), (-1.2, 8.6),
        (1.8, 8.4), (3.4, 7.2), (-4.5, 1.8), (1.4, 0.9),
    ]
    for i, (cx, cz) in enumerate(spots):
        add_box(f"confetti_{i}", (cx, 0.018, cz), (0.24, 0.025, 0.16), conf_mats[i % 4], col, rot_y=i * 0.7)


def build_police_station(m, col):
    """Spacious Hollow Furnished Police Station: interior x in [-24.8, -16.6] (8.2m W), z in [-16.8, -6.2] (10.6m D), floor y = 0.90."""
    grp = add_empty("building_police", (0.0, 0.0, 0.0), col)
    y0 = 0.90
    y_top = 5.65
    x0, x1 = -24.8, -16.6
    z0, z1 = -16.8, -6.2
    cx = (x0 + x1) * 0.5  # -20.7
    cz = (z0 + z1) * 0.5  # -11.5
    t = 0.36

    # Interior oak plank floor + SMC welcome mat inside doorway
    add_floor_plane("pol_int_floor", (cx, y0 + 0.022, cz), x1 - x0, z1 - z0, m["pol_floor"], col, grp)
    add_floor_plane("pol_mat_smc", (-20.4, y0 + 0.036, -7.15), 1.90, 1.00, m["mat_smc"], col, grp)

    # 4 REAL HOLLOW WALLS with wide doorway & clear window cutouts!
    # Front wall (z = -6.2): door [-21.40, -19.40] (y0..3.50), front window [-24.10, -22.10] (1.95..3.65)
    add_wall_z(
        "pol_wall_front", x0 - t * 0.5, x1 + t * 0.5, z1, y0, y_top, t,
        openings=[(-24.10, -22.10, 1.95, 3.65), (-21.40, -19.40, y0, 3.50)],
        mat_ext=m["stone_blocks"], mat_int=m["pol_wall"], ext_dir=1, col=col, parent=grp,
    )
    # Left wall (x = -24.8): wide clear side window z in [-13.20, -9.80] (1.95..3.75)
    add_wall_x(
        "pol_wall_left", x0, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t,
        openings=[(-13.20, -9.80, 1.95, 3.75)],
        mat_ext=m["stone_blocks"], mat_int=m["pol_wall"], ext_dir=-1, col=col, parent=grp,
    )
    # Right wall (x = -16.6): solid wall hosting 警署公告栏 & green sideboard
    add_wall_x(
        "pol_wall_right", x1, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t,
        openings=[],
        mat_ext=m["stone_blocks"], mat_int=m["pol_wall"], ext_dir=1, col=col, parent=grp,
    )
    # Back wall (z = -16.8): scenic rear mountain window x in [-23.90, -21.50] (2.10..3.80)
    add_wall_z(
        "pol_wall_back", x0 - t * 0.5, x1 + t * 0.5, z0, y0, y_top, t,
        openings=[(-23.90, -21.50, 2.10, 3.80)],
        mat_ext=m["stone_blocks"], mat_int=m["pol_wall"], ext_dir=-1, col=col, parent=grp,
    )

    # Exterior corner stone quoins
    for sx, sz in ((x0 - 0.14, z1 + 0.14), (x1 + 0.14, z1 + 0.14), (x0 - 0.14, z0 - 0.14)):
        for i, sy in enumerate((1.35, 2.30, 3.25, 4.20, 5.10)):
            add_box(f"pol_quo_{sx:.1f}_{sz:.1f}_{i}", (sx, sy, sz), (0.34, 0.38, 0.34), m["stone_cream"], col, grp)

    # Hinged Police Wooden Door pivoted cleanly at LEFT hinge edge (-21.35, 0.90, -6.2)!
    add_arch_molding("pol_door_mold", (-20.4, y0, z1 + 0.16), 2.02, 2.58, 0.42, 0.22, 0.16, m["stone_cream"], segs=10, col=col, parent=grp)
    add_hinged_door(
        "anim_door_police", (-21.35, y0, z1), 1.90, 2.56, "left",
        m["wood_dark"], m["wood_warm"], m["gold"], col=col, parent=grp,
    )

    # 3 Real See-Through Clear Windows!
    add_clear_window("pol_win_front", (-23.10, 2.80, z1), 2.00, 1.70, m["wood_dark"], m["glass_clear"], mullions=(2, 1), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp)
    for sx in (-24.26, -21.94):
        add_box(f"pol_fshut_{sx:.1f}", (sx, 2.80, z1 + 0.22), (0.30, 1.62, 0.08), m["roof_blue"], col, grp)
    add_clear_window("pol_win_left", (x0, 2.85, -11.50), 3.40, 1.80, m["wood_dark"], m["glass_clear"], rot_y=math.pi / 2.0, mullions=(3, 1), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp)
    add_clear_window("pol_win_back", (-22.70, 2.95, z0), 2.40, 1.70, m["wood_dark"], m["glass_clear"], mullions=(2, 1), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp)

    # Exterior iconic MOLE police shield crest, blue police lantern & NEW REPORT board!
    add_sign_plane("police_crest", (-20.4, 4.78, z1 + 0.22), 1.38, 1.38, m["sig_police"], col=col, parent=grp)
    add_box("pol_larm", (-18.95, 3.35, z1 + 0.34), (0.10, 0.09, 0.38), m["lamp_dark"], col, grp)
    add_cyl("pol_lcap", (-18.95, 3.28, z1 + 0.50), 0.19, 0.14, m["lamp_dark"], verts=8, radius_top=0.05, col=col, parent=grp)
    add_cyl("pol_lglass", (-18.95, 3.04, z1 + 0.50), 0.14, 0.32, m["lamp_blue"], verts=8, radius_top=0.17, col=col, parent=grp)
    # NEW REPORT chalkboard on right pier of Police front facade
    add_box("pol_rep_bk", (-17.90, 2.20, z1 + 0.22), (1.72, 0.90, 0.10), m["wood_dark"], col, grp)
    add_sign_plane("pol_rep_fc", (-17.90, 2.20, z1 + 0.29), 1.60, 0.80, m["sig_report"], col=col, parent=grp)

    # === ROOF & CEILING CUTAWAY GROUP (`cutaway_police`) ===
    cut = add_empty("cutaway_police", (0.0, 0.0, 0.0), col, grp)
    for bi, bz in enumerate((-14.6, -11.5, -8.4)):
        add_box(f"pol_cbeam_{bi}", (cx, y_top - 0.22, bz), (8.0, 0.26, 0.28), m["wood_dark"], col, cut)
    add_box("pol_roof_eave", (cx, y_top + 0.14, cz), (9.05, 0.34, 11.45), m["roof_blue"], col, cut, bevel=0.05)
    add_curved_shingle_roof("pol_roof_arch", (cx, y_top + 0.28, cz), 9.00, 5.65, 0.44, m["roof_blue_shingle"], segs=14, col=col, parent=cut)
    for bx in (-23.8, -21.7, -19.6, -17.5):
        add_box(f"pol_eave_br_{bx:.1f}", (bx, y_top - 0.12, -5.85), (0.20, 0.30, 0.38), m["wood_dark"], col, cut)

    # === SPACIOUS FURNISHED POLICE INTERIOR (y = 0.92, generous central lobby!) ===
    add_box("pol_wain_r", (x1 - 0.20, y0 + 0.65, cz), (0.08, 1.30, 10.1), m["wood_warm"], col, grp)
    add_box("pol_wain_b", (-18.8, y0 + 0.65, z0 + 0.20), (4.2, 1.30, 0.08), m["wood_warm"], col, grp)

    # Officer Ai'er's desk area (back-right: x=-19.2, z=-13.2) + spacious Purple Rug
    add_floor_plane("pol_rug_p", (-19.2, y0 + 0.032, -13.7), 3.8, 3.2, m["pol_rug_p"], col, grp)
    add_box("pol_desk", (-19.2, y0 + 0.52, -13.2), (2.40, 1.00, 0.96), m["wood_warm"], col, grp, bevel=0.04)
    add_box("pol_desk_top", (-19.2, y0 + 1.05, -13.2), (2.54, 0.10, 1.06), m["wood_dark"], col, grp, bevel=0.02)
    add_sign_plane("pol_plate_aier", (-19.2, y0 + 0.72, -12.70), 1.15, 0.36, m["plate_aier"], col=col, parent=grp)
    # Black MOLE ledger
    add_box("pol_ledger", (-18.42, y0 + 1.16, -13.18), (0.52, 0.10, 0.60), m["pol_ledger"], col, grp, rot_y=-0.12)
    add_box("pol_ledger_g", (-18.42, y0 + 1.22, -13.18), (0.36, 0.025, 0.14), m["gold"], col, grp, rot_y=-0.12)

    # CLICKABLE Green Banker Lamp (`interact_police_lamp`) on Ai'er's desk!
    lamp = add_empty("interact_police_lamp", (-20.02, y0 + 1.10, -13.20), col, grp)
    add_cyl("pol_bl_base", (0.0, 0.04, 0.0), 0.14, 0.08, m["gold"], verts=10, col=col, parent=lamp)
    add_cyl("pol_bl_stem", (0.0, 0.22, 0.0), 0.04, 0.32, m["gold"], verts=8, col=col, parent=lamp)
    add_box("pol_bl_shade", (0.0, 0.40, 0.0), (0.42, 0.20, 0.26), m["pol_lamp_g"], col, lamp, bevel=0.05)

    # Chief's red captain's chair behind desk (clear of npc_aier at (-19.2, 1.25, -14.55))
    add_box("pol_chair_f", (-19.2, y0 + 0.96, -15.42), (1.08, 1.26, 0.20), m["gold"], col, grp, bevel=0.06)
    add_box("pol_chair_c", (-19.2, y0 + 0.96, -15.32), (0.90, 1.08, 0.14), m["red_bold"], col, grp, bevel=0.05)

    # Back-right wall decorations: portrait, honor cert, POLICE emblem!
    add_sign_plane("pol_portrait", (-19.45, y0 + 2.85, z0 + 0.22), 1.40, 1.75, m["pol_port"], col=col, parent=grp)
    add_sign_plane("pol_cert", (-17.75, y0 + 3.25, z0 + 0.22), 1.15, 0.78, m["pol_cert"], col=col, parent=grp)
    add_sign_plane("pol_emblem", (-17.75, y0 + 2.15, z0 + 0.23), 1.08, 1.08, m["pol_emb"], col=col, parent=grp)

    # Tall green 5-drawer filing cabinet back-left (-23.2, z=-16.10)
    add_box("pol_file_cab", (-23.20, y0 + 1.15, -16.10), (1.08, 2.35, 0.82), m["pol_cab"], col, grp, bevel=0.04)
    for di in range(4):
        dy = y0 + 0.38 + di * 0.52
        add_box(f"pol_fdrw_{di}", (-23.20, dy, -15.68), (0.90, 0.38, 0.05), m["pol_cab_d"], col, grp)
        add_box(f"pol_fhnd_{di}", (-23.20, dy, -15.64), (0.24, 0.05, 0.05), m["gold"], col, grp)

    # Plush tufted blue sofa & coffee table neatly tucked along LEFT window wall (huge open aisle!)
    add_box("pol_sofa_b", (-24.05, y0 + 0.32, -11.4), (0.86, 0.42, 2.75), m["pol_sofa"], col, grp, bevel=0.08)
    add_box("pol_sofa_bk", (-24.36, y0 + 0.80, -11.4), (0.30, 0.84, 2.75), m["pol_sofa"], col, grp, bevel=0.08)
    for cz_s in (-12.20, -11.40, -10.60):
        add_sphere(f"pol_sofa_c_{cz_s:.1f}", (-23.95, y0 + 0.54, cz_s), 0.40, m["pol_sofa_hi"], segs=10, rings=7, scale=(0.9, 0.42, 0.9), col=col, parent=grp)
    add_box("pol_coffee_t", (-22.80, y0 + 0.32, -11.4), (0.82, 0.56, 1.85), m["pol_wall"], col, grp, bevel=0.05)

    # Framed Patrol Map on left wall back of window
    add_box("pol_map_f", (x0 + 0.22, y0 + 2.45, -14.70), (0.08, 1.40, 1.85), m["wood_warm"], col, grp)
    add_sign_plane("pol_map_img", (x0 + 0.28, y0 + 2.45, -14.70), 1.72, 1.26, m["patrol_map"], rot_y=math.pi / 2.0, col=col, parent=grp)

    # Right-wall 警署公告栏 + green sideboard cabinet + CLICKABLE Golden Trophy (`interact_police_trophy`)!
    add_box("pol_sideboard", (-17.22, y0 + 0.54, -10.0), (0.84, 1.08, 3.20), m["pol_cab"], col, grp, bevel=0.04)
    for zi in range(3):
        zz = -11.00 + zi * 1.00
        add_box(f"pol_sb_d_{zi}", (-17.65, y0 + 0.54, zz), (0.05, 0.72, 0.84), m["pol_cab_d"], col, grp)
        add_sphere(f"pol_sb_k_{zi}", (-17.70, y0 + 0.54, zz), 0.045, m["gold"], segs=7, rings=5, col=col, parent=grp)

    trophy = add_empty("interact_police_trophy", (-17.20, y0 + 1.08, -10.0), col, grp)
    t_prof = [(0.22, 0.0), (0.18, 0.12), (0.08, 0.22), (0.10, 0.34), (0.30, 0.62), (0.34, 0.76), (0.28, 0.80)]
    add_lathe("pol_trophy_cup", (0, 0, 0), t_prof, m["gold"], segs=14, col=col, parent=trophy)
    for tz in (-0.22, 0.22):
        add_torus(f"pol_tr_h_{tz:.2f}", (0, 0.52, tz), 0.12, 0.032, m["gold"], major_seg=10, minor_seg=5, col=col, parent=trophy, rot_y=math.pi / 2.0)

    # Police cap on sideboard
    add_sphere("pol_sb_cap", (-17.20, y0 + 1.24, -11.05), 0.26, m["pol_cap"], segs=10, rings=7, scale=(1.1, 0.55, 1.2), col=col, parent=grp)
    # 警署公告栏 above sideboard
    add_box("pol_board_fr", (x1 - 0.22, y0 + 2.55, -10.0), (0.12, 1.80, 2.75), m["wood_warm"], col, grp)
    add_sign_plane("pol_board_fc", (x1 - 0.29, y0 + 2.55, -10.0), 2.58, 1.64, m["pol_board"], rot_y=-math.pi / 2.0, col=col, parent=grp)
    add_sphere("pol_board_lp", (x1 - 0.26, y0 + 3.55, -10.0), 0.18, m["pol_lamp_c"], segs=9, rings=6, col=col, parent=grp)


def build_newspaper_office(m, col):
    """Spacious Hollow Furnished 2nd-Floor 摩尔报社: interior x in [-16.0, -8.4] (7.6m W), z in [-18.0, -8.4] (9.6m D), floor y = 3.20."""
    grp = add_empty("building_press", (0.0, 0.0, 0.0), col)
    y_g = 0.90
    y0 = 3.20
    y_top = 7.45
    x0, x1 = -16.0, -8.4
    z0, z1 = -18.0, -8.4
    cx = (x0 + x1) * 0.5  # -12.2
    cz = (z0 + z1) * 0.5  # -13.2
    t = 0.34

    # Ground-floor structural base supporting the 2F newsroom (y = 0.90 .. 3.20)
    add_box("press_1f_base", (cx, y_g + 1.15, cz), (7.76, 2.30, 9.76), m["wall_cream"], col, grp)
    add_box("press_1f_stone", (cx, y_g + 0.45, -8.32), (7.84, 0.90, 0.22), m["stone_blocks"], col, grp)
    # Classic NEW REPORT board & warm porch lantern tucked under the 2F veranda!
    add_box("press_rep_bk", (-13.6, y_g + 1.25, -8.20), (2.40, 1.12, 0.12), m["wood_dark"], col, grp)
    add_sign_plane("press_rep_fc", (-13.6, y_g + 1.25, -8.12), 2.26, 1.00, m["sig_report"], col=col, parent=grp)
    add_cyl("press_ulan_rod", (-13.6, y_g + 2.05, -6.55), 0.03, 0.32, m["lamp_dark"], verts=7, col=col, parent=grp)
    add_sphere("press_ulan_glow", (-13.6, y_g + 1.84, -6.55), 0.17, m["lamp_glow"], segs=9, rings=7, col=col, parent=grp)

    # Projecting 2nd-floor wooden veranda balcony (y = 3.20, x in [-16.1, -7.8], z in [-8.4, -5.6])
    add_box("press_balcony_deck", (-11.95, y0 - 0.11, -7.0), (8.30, 0.22, 2.85), m["wood_warm"], col, grp, bevel=0.04)
    add_box("press_balcony_fascia", (-11.95, y0 - 0.24, -5.58), (8.38, 0.16, 0.16), m["wood_dark"], col, grp)
    for px in (-15.9, -13.1, -10.25):
        add_box(f"press_vp_{px:.1f}", (px, y_g + 1.08, -5.72), (0.22, 2.16, 0.22), m["wood_dark"], col, grp)
        add_box(f"press_vc_{px:.1f}", (px, y_g + 1.88, -6.08), (0.16, 0.50, 0.56), m["wood_warm"], col, grp, rot_xyz=(0.75, 0, 0))

    # Turned wooden balusters along balcony front (x in [-16.0, -10.25] leaving staircase top x in [-10.2, -7.8] OPEN!)
    bal_prof = [(0.10, 0.0), (0.10, 0.10), (0.065, 0.22), (0.11, 0.42), (0.065, 0.62), (0.095, 0.72)]
    newel_prof = [(0.15, 0.0), (0.14, 0.15), (0.12, 0.76), (0.17, 0.88), (0.09, 1.00), (0.01, 1.06)]
    add_box("press_rail_top", (-13.12, y0 + 0.78, -5.66), (5.80, 0.13, 0.16), m["wood_light"], col, grp, bevel=0.03)
    for i in range(12):
        add_lathe(f"press_bal_{i}", (-15.80 + i * 0.49, y0, -5.66), bal_prof, m["wood_light"], segs=8, col=col, parent=grp)
    add_lathe("press_post_l", (-16.00, y0, -5.66), newel_prof, m["wood_warm"], segs=10, col=col, parent=grp)
    add_lathe("press_post_r", (-10.22, y0, -5.66), newel_prof, m["wood_warm"], segs=10, col=col, parent=grp)
    # Left side balcony railing
    add_box("press_rail_side_l", (-16.00, y0 + 0.78, -7.0), (0.16, 0.13, 2.75), m["wood_light"], col, grp)
    for i in range(4):
        add_lathe(f"press_sbal_{i}", (-16.00, y0, -7.95 + i * 0.60), bal_prof, m["wood_light"], segs=8, col=col, parent=grp)

    # Iconic Curved-Flare Wooden Staircase (x in [-10.2, -7.8], z in [-5.6, -2.0], y: 3.20 -> 0.90)
    st_grp = add_empty("press_staircase", (-9.0, y_g, -5.6), col, grp)
    steps = 11
    for i in range(steps):
        t_s = i / float(steps - 1)
        sy = 2.22 * (1.0 - t_s) + 0.10
        sz = t_s * 3.55
        sw = 2.25 + (t_s * t_s) * 0.44
        add_box(f"press_step_{i}", (0.0, sy, sz), (sw, 0.23, 0.44), m["wood_light"], col, st_grp, bevel=0.02)
    add_box("press_stair_carriage", (0.0, 1.02, 1.75), (2.06, 0.34, 4.15), m["wood_dark"], col, st_grp, rot_xyz=(0.56, 0, 0))
    for side, sx_top, sx_bot in (("l", -1.14, -1.32), ("r", 1.14, 1.32)):
        mx = (sx_top + sx_bot) * 0.5
        yaw = math.atan2(sx_bot - sx_top, 3.55)
        add_box(f"press_ban_{side}", (mx, 1.78, 1.78), (0.15, 0.16, 4.30), m["wood_warm"], col, st_grp, rot_xyz=(0.56, yaw, 0), bevel=0.03)
        for p in range(4):
            pt = p / 3.0
            add_lathe(f"press_sp_{side}_{p}", (sx_top + (sx_bot - sx_top) * pt, 2.25 - pt * 2.05, 0.15 + pt * 3.30), bal_prof, m["wood_warm"], segs=8, col=col, parent=st_grp)
        add_lathe(f"press_bn_{side}", (sx_bot, 0.08, 3.62), newel_prof, m["wood_light"], segs=10, col=col, parent=st_grp)

    # === 2ND-FLOOR HOLLOW FURNISHED NEWSROOM (floor y = 3.20) ===
    add_floor_plane("pr_int_floor", (cx, y0 + 0.022, cz), x1 - x0, z1 - z0, m["pr_floor"], col, grp)
    add_floor_plane("pr_mat_new", (cx, y0 + 0.036, -9.25), 1.90, 1.00, m["mat_new"], col, grp)

    # Front balcony wall (z = -8.4): door [-13.15, -11.25] (3.20..5.70), left win [-15.40, -13.80], right win [-10.60, -9.00]
    add_wall_z(
        "pr_wall_front", x0 - t * 0.5, x1 + t * 0.5, z1, y0, y_top, t,
        openings=[(-15.40, -13.80, 4.05, 5.65), (-13.15, -11.25, y0, 5.70), (-10.60, -9.00, 4.05, 5.65)],
        mat_ext=m["wall_cream"], mat_int=m["pr_wall"], ext_dir=1, col=col, parent=grp,
    )
    # Right side wall (x = -8.4): see-through window ABOVE Guide's eave (y = 4.90..6.45, z in [-14.80, -12.20])!
    add_wall_x(
        "pr_wall_right", x1, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t,
        openings=[(-14.80, -12.20, 4.90, 6.45)],
        mat_ext=m["wall_cream"], mat_int=m["pr_wall"], ext_dir=1, col=col, parent=grp,
    )
    # Left side wall (x = -16.0): solid hosting Growth Poster & News Cover 2
    add_wall_x(
        "pr_wall_left", x0, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t,
        openings=[],
        mat_ext=m["wall_cream"], mat_int=m["pr_wall"], ext_dir=-1, col=col, parent=grp,
    )
    # Back wall (z = -18.0): scenic mountain window behind Tutu's corner (x in [-11.00, -9.20], y in [4.65, 6.25])
    add_wall_z(
        "pr_wall_back", x0 - t * 0.5, x1 + t * 0.5, z0, y0, y_top, t,
        openings=[(-11.00, -9.20, 4.65, 6.25)],
        mat_ext=m["wall_cream"], mat_int=m["pr_wall"], ext_dir=-1, col=col, parent=grp,
    )

    # Half-timber exterior framing
    for tx in (x0 - 0.08, x1 + 0.08):
        add_box(f"pr_timb_{tx:.1f}", (tx, 5.32, z1 + 0.14), (0.20, 4.25, 0.12), m["wood_warm"], col, grp)

    # Hinged Press Door with real see-through upper window pivoted at (-13.10, 3.20, -8.4)!
    add_arch_molding("pr_door_mold", (cx, y0, z1 + 0.15), 1.92, 2.48, 0.40, 0.20, 0.15, m["wood_dark"], segs=10, col=col, parent=grp)
    add_hinged_door(
        "anim_door_press", (-13.10, y0, z1), 1.80, 2.46, "left",
        m["wood_dark"], m["wood_light"], m["gold"], glass_mat=m["glass_clear"], round_win=True, col=col, parent=grp,
    )

    # 4 Real See-Through Clear Windows!
    add_clear_window("pr_win_fr", (-9.80, 4.85, z1), 1.60, 1.60, m["wood_dark"], m["glass_clear"], mullions=(2, 1), depth=t + 0.04, sill_mat=m["wood_warm"], col=col, parent=grp)
    add_clear_window("pr_win_fl", (-14.60, 4.85, z1), 1.60, 1.60, m["wood_dark"], m["glass_clear"], mullions=(2, 1), depth=t + 0.04, sill_mat=m["wood_warm"], col=col, parent=grp)
    add_clear_window("pr_win_right", (x1, 5.675, -13.50), 2.60, 1.55, m["wood_dark"], m["glass_clear"], rot_y=math.pi / 2.0, mullions=(2, 1), depth=t + 0.04, sill_mat=m["wood_warm"], col=col, parent=grp)
    add_clear_window("pr_win_back", (-10.10, 5.45, z0), 1.80, 1.60, m["wood_dark"], m["glass_clear"], mullions=(2, 1), depth=t + 0.04, sill_mat=m["wood_warm"], col=col, parent=grp)

    # Iconic Rolled Parchment MOLE Scroll Sign cleanly above balcony door!
    add_box("moly_back", (cx, 6.62, z1 + 0.36), (2.45, 1.04, 0.14), m["wall_cream"], col, grp, bevel=0.04)
    add_sign_plane("moly_sign", (cx, 6.62, z1 + 0.45), 2.32, 0.94, m["sig_moly"], col=col, parent=grp)
    add_cyl("moly_sc_t", (cx, 7.16, z1 + 0.38), 0.16, 2.68, m["wall_tan"], verts=10, col=col, parent=grp, rot_xyz=(0, 0, math.pi / 2.0))
    add_cyl("moly_sc_b", (cx, 6.08, z1 + 0.38), 0.13, 2.62, m["wall_tan"], verts=10, col=col, parent=grp, rot_xyz=(0, 0, math.pi / 2.0))

    # === ROOF & CEILING CUTAWAY GROUP (`cutaway_press`) ===
    cut = add_empty("cutaway_press", (0.0, 0.0, 0.0), col, grp)
    for bi, bz in enumerate((-16.0, -13.2, -10.4)):
        add_box(f"pr_cbeam_{bi}", (cx, y_top - 0.18, bz), (7.5, 0.24, 0.26), m["wood_dark"], col, cut)
    # 2 vintage newsroom green enamel pendant lamps inside cutaway
    for pi, (lx, lz) in enumerate(((-12.5, -13.2), (-10.1, -14.7))):
        add_cyl(f"pr_pnd_r_{pi}", (lx, 6.80, lz), 0.03, 0.95, m["gold"], verts=7, col=col, parent=cut)
        add_cyl(f"pr_pnd_s_{pi}", (lx, 6.26, lz), 0.38, 0.22, m["pr_enamel"], verts=12, radius_top=0.11, col=col, parent=cut)
        add_sphere(f"pr_pnd_b_{pi}", (lx, 6.18, lz), 0.10, m["lamp_glow"], segs=8, rings=6, col=col, parent=cut)
    add_box("pr_roof_eave", (cx, y_top + 0.12, cz), (8.60, 0.34, 10.50), m["roof_blue"], col, cut, bevel=0.05)
    add_curved_shingle_roof("pr_roof_arch", (cx, y_top + 0.26, cz), 8.55, 5.20, 0.44, m["roof_blue_shingle"], segs=14, col=col, parent=cut)

    # === SPACIOUS FURNISHED 2F NEWSROOM INTERIOR (floor y = 3.22) ===
    # Tall sage-green 2008-2015 Archive Drawer Cabinet along back-left wall!
    add_box("pr_archive_body", (-14.10, y0 + 1.50, -17.45), (2.80, 2.95, 0.84), m["pr_archive"], col, grp, bevel=0.04)
    add_sign_plane("pr_archive_face", (-14.10, y0 + 1.05, -17.00), 2.64, 1.58, m["pr_drawers"], col=col, parent=grp)
    # Framed Mole Reporter Poster & 《摩尔时报》 cover on back & left walls!
    add_box("pr_poster_f", (-14.10, y0 + 3.45, z0 + 0.22), (2.42, 1.08, 0.08), m["wood_dark"], col, grp)
    add_sign_plane("pr_poster_i", (-14.10, y0 + 3.45, z0 + 0.27), 2.28, 0.98, m["pr_reporter"], col=col, parent=grp)
    add_sign_plane("pr_growth_p", (x0 + 0.22, y0 + 2.05, -14.8), 1.30, 2.40, m["pr_growth"], rot_y=math.pi / 2.0, col=col, parent=grp)
    add_box("pr_cov2_f", (x0 + 0.20, y0 + 2.10, -11.4), (0.08, 1.45, 1.15), m["wood_dark"], col, grp)
    add_sign_plane("pr_cov2_i", (x0 + 0.25, y0 + 2.10, -11.4), 1.04, 1.34, m["news_cover2"], rot_y=math.pi / 2.0, col=col, parent=grp)

    # Central newsroom worktable (-12.50, y=3.22, z=-13.20) with CLICKABLE Newspaper Stack (`interact_press_stack`) + pizza & drink!
    add_box("pr_table_top", (-12.50, y0 + 0.72, -13.20), (2.00, 0.14, 1.50), m["wood_warm"], col, grp, bevel=0.03)
    for lx in (-13.32, -11.68):
        for lz in (-13.78, -12.62):
            add_box(f"pr_tleg_{lx:.1f}_{lz:.1f}", (lx, y0 + 0.36, lz), (0.14, 0.72, 0.14), m["wood_dark"], col, grp)

    nstack = add_empty("interact_press_stack", (-12.88, y0 + 0.79, -13.42), col, grp, rot_y=0.14)
    add_box("pr_ns_body", (0.0, 0.42, 0.0), (0.66, 0.84, 0.58), m["pr_paper"], col, nstack, bevel=0.02)
    for ni in range(4):
        add_box(f"pr_ns_div_{ni}", (0.0, 0.16 + ni * 0.20, 0.0), (0.68, 0.025, 0.60), m["pr_burlap"], col, nstack)
    add_floor_plane("pr_ns_top", (0.0, 0.85, 0.0), 0.64, 0.56, m["news_front"], col=col, parent=nstack)

    # Pepperoni pizza + iced drink + inkwell on table
    add_box("pr_pizza_box", (-11.95, y0 + 0.84, -12.85), (0.54, 0.07, 0.50), m["wood_light"], col, grp, rot_y=-0.2)
    add_cyl("pr_pizza", (-11.95, y0 + 0.90, -12.85), 0.22, 0.04, m["pr_pizza"], verts=12, col=col, parent=grp)
    add_cyl("pr_drink", (-11.82, y0 + 0.94, -13.45), 0.09, 0.24, m["wood_dark"], verts=10, radius_top=0.11, col=col, parent=grp)
    add_cyl("pr_straw", (-11.80, y0 + 1.12, -13.45), 0.02, 0.22, m["pr_cup"], verts=6, col=col, parent=grp)
    add_cyl("pr_inkwell", (-13.12, y0 + 0.86, -12.82), 0.08, 0.12, m["pr_ink"], verts=10, col=col, parent=grp)

    # Cozy leather armchair near Amy + burlap mailbag in front-left corner
    add_sphere("pr_armc_s", (-15.20, y0 + 0.34, -12.4), 0.46, m["pr_sofa"], segs=10, rings=7, scale=(1.0, 0.55, 1.0), col=col, parent=grp)
    add_sphere("pr_armc_b", (-15.48, y0 + 0.72, -12.4), 0.44, m["pr_sofa"], segs=10, rings=7, scale=(0.55, 1.05, 1.0), col=col, parent=grp)
    bag_prof = [(0.02, 0.0), (0.36, 0.04), (0.48, 0.24), (0.44, 0.52), (0.28, 0.74), (0.38, 0.88)]
    add_lathe("pr_mailbag", (-15.15, y0 + 0.02, -9.80), bag_prof, m["pr_burlap"], segs=12, col=col, parent=grp)

    # Tutu Editor's Oak Desk area (back-right: x=-10.1, z=-14.7) + Pink Rug + CLICKABLE Typewriter (`interact_press_typewriter`)!
    add_floor_plane("pr_rug_pk", (-10.1, y0 + 0.032, -15.2), 2.85, 3.05, m["pr_rug_pk"], col, grp)
    add_box("pr_tutu_desk", (-10.1, y0 + 0.50, -14.7), (1.90, 0.96, 0.84), m["wood_warm"], col, grp, bevel=0.04)
    add_box("pr_tutu_dtop", (-10.1, y0 + 1.00, -14.7), (2.04, 0.10, 0.94), m["wood_light"], col, grp, bevel=0.03)
    add_sign_plane("pr_tutu_plate", (-10.1, y0 + 0.68, -14.25), 1.00, 0.34, m["plate_tutu"], col=col, parent=grp)

    tw = add_empty("interact_press_typewriter", (-10.18, y0 + 1.06, -14.66), col, grp)
    add_box("pr_tw_base", (0.0, 0.09, 0.0), (0.48, 0.18, 0.44), m["pr_ink"], col, tw, bevel=0.03)
    add_box("pr_tw_keys", (0.0, 0.12, 0.16), (0.40, 0.10, 0.18), m["silver"], col, tw, rot_xyz=(0.32, 0, 0))
    add_cyl("pr_tw_roll", (0.0, 0.22, -0.10), 0.07, 0.56, m["silver"], verts=10, col=col, parent=tw, rot_xyz=(0, 0, math.pi / 2.0))
    add_box("pr_tw_paper", (0.0, 0.36, -0.14), (0.34, 0.28, 0.03), m["pr_paper"], col, tw, rot_xyz=(-0.22, 0, 0))

    # Pink editor desk lamp & pink swivel chair behind Tutu (clear of npc_tutu at (-10.1, 3.55, -15.9))
    add_cyl("pr_tdl_b", (-9.40, y0 + 1.08, -14.62), 0.11, 0.05, m["gold"], verts=8, col=col, parent=grp)
    add_cyl("pr_tdl_s", (-9.40, y0 + 1.28, -14.62), 0.03, 0.36, m["gold"], verts=7, col=col, parent=grp)
    add_cyl("pr_tdl_sh", (-9.40, y0 + 1.48, -14.62), 0.20, 0.18, m["pr_cup"], verts=10, radius_top=0.08, col=col, parent=grp)
    add_sphere("pr_tutu_ch_s", (-10.1, y0 + 0.48, -16.72), 0.38, m["pr_cup"], segs=10, rings=7, scale=(1.0, 0.36, 1.0), col=col, parent=grp)
    add_box("pr_tutu_ch_b", (-10.1, y0 + 0.92, -16.98), (0.68, 0.80, 0.16), m["pr_cup"], col, grp, bevel=0.06)


def build_guide_house(m, col):
    """Spacious Hollow Furnished 爱心向导社: interior x in [-7.6, -0.4] (7.2m W), z in [-16.8, -7.0] (9.8m D), floor y = 0.90."""
    grp = add_empty("building_guide", (0.0, 0.0, 0.0), col)
    y0 = 0.90
    y_top = 4.85
    x0, x1 = -7.6, -0.4
    z0, z1 = -16.8, -7.0
    cx = (x0 + x1) * 0.5  # -4.0
    cz = (z0 + z1) * 0.5  # -11.9
    t = 0.34

    # Interior warm honey wood plank floor
    add_floor_plane("gd_int_floor", (cx, y0 + 0.022, cz), x1 - x0, z1 - z0, m["gd_floor"], col, grp)

    # 4 REAL HOLLOW WALLS with wide arched entrance & 4 see-through windows!
    # Front wall (z = -7.0): entrance [-5.10, -2.90] (y0..3.50), flanking windows [-7.20, -5.60] & [-2.40, -0.80]
    add_wall_z(
        "gd_wall_front", x0 - t * 0.5, x1 + t * 0.5, z1, y0, y_top, t,
        openings=[(-7.20, -5.60, 1.80, 3.45), (-5.10, -2.90, y0, 3.50), (-2.40, -0.80, 1.80, 3.45)],
        mat_ext=m["stone_blocks"], mat_int=m["gd_wall"], ext_dir=1, col=col, parent=grp,
    )
    add_wall_x("gd_wall_left", x0, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t, openings=[], mat_ext=m["stone_blocks"], mat_int=m["gd_wall"], ext_dir=-1, col=col, parent=grp)
    add_wall_x("gd_wall_right", x1, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t, openings=[], mat_ext=m["stone_blocks"], mat_int=m["gd_wall"], ext_dir=1, col=col, parent=grp)
    # Back wall (z = -16.8): 2 rear garden see-through windows [-7.15, -5.65] & [-2.35, -0.85]
    add_wall_z(
        "gd_wall_back", x0 - t * 0.5, x1 + t * 0.5, z0, y0, y_top, t,
        openings=[(-7.15, -5.65, 1.90, 3.60), (-2.35, -0.85, 1.90, 3.60)],
        mat_ext=m["stone_blocks"], mat_int=m["gd_wall"], ext_dir=-1, col=col, parent=grp,
    )

    # Corner stone quoins on front facade
    for sx in (x0 - 0.12, x1 + 0.12):
        for i, sy in enumerate((1.35, 2.25, 3.15, 4.05)):
            add_box(f"gd_quo_{sx:.1f}_{i}", (sx, sy, z1 + 0.14), (0.34, 0.36, 0.24), m["stone_cream"], col, grp)

    # Double Hinged Glass-Pane Swinging Doors (`anim_door_guide_L`, `anim_door_guide_R`)!
    add_arch_molding("gd_door_mold", (cx, y0, z1 + 0.15), 2.22, 2.58, 0.52, 0.22, 0.16, m["stone_cream"], segs=10, col=col, parent=grp)
    add_hinged_door("anim_door_guide_L", (-5.06, y0, z1), 1.05, 2.56, "left", m["wood_dark"], m["wood_warm"], m["gold"], glass_mat=m["glass_clear"], multi_pane=True, col=col, parent=grp)
    add_hinged_door("anim_door_guide_R", (-2.94, y0, z1), 1.05, 2.56, "right", m["wood_dark"], m["wood_warm"], m["gold"], glass_mat=m["glass_clear"], multi_pane=True, col=col, parent=grp)

    # Projecting striped arched awning above doorway
    aw_mats = [m["sky_rail"], m["stucco_white"], m["stripe_yellow"], m["stucco_white"], m["sky_rail"]]
    for ai in range(5):
        ax = (cx - 1.12) + ai * 0.56
        ang = (ai - 2) * -0.15
        ay = 3.92 - abs(ai - 2) * 0.06
        add_box(f"gd_awn_{ai}", (ax, ay, z1 + 0.62), (0.54, 0.10, 0.92), aw_mats[ai], col, grp, rot_xyz=(0.36, 0, ang), bevel=0.02)

    # 4 Real See-Through Clear Windows (2 front + 2 rear) with scalloped magenta interior curtains & front flower boxes!
    for tag, wx in (("fl", -6.40), ("fr", -1.60)):
        add_clear_window(f"gd_win_{tag}", (wx, 2.625, z1), 1.60, 1.65, m["wood_warm"], m["glass_clear"], mullions=(2, 1), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp)
        add_box(f"gd_fbox_{tag}", (wx, 1.60, z1 + 0.30), (1.58, 0.28, 0.30), m["wood_warm"], col, grp)
        add_leaf_cluster(f"gd_flf_{tag}", (wx, 1.82, z1 + 0.32), 10, (0.64, 0.14, 0.14), 0.20, m["leaf1"], col=col, parent=grp, seed=60 + (0 if tag == "fl" else 1))
        for s_tag, dx in (("l", -0.76), ("r", 0.76)):
            add_cyl(f"gd_fdr_{tag}_{s_tag}", (wx + dx, 2.625, z1 - 0.24), 0.13, 1.72, m["gd_curtain"], verts=8, col=col, parent=grp)

    for tag, wx in (("bl", -6.40), ("br", -1.60)):
        add_clear_window(f"gd_win_{tag}", (wx, 2.75, z0), 1.50, 1.70, m["wood_warm"], m["glass_clear"], mullions=(2, 1), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp)
        for s_tag, dx in (("l", -0.72), ("r", 0.72)):
            add_cyl(f"gd_bdr_{tag}_{s_tag}", (wx + dx, 2.75, z0 + 0.24), 0.14, 1.80, m["gd_curtain"], verts=8, col=col, parent=grp)
        add_sphere(f"gd_bswg_{tag}", (wx, 3.62, z0 + 0.26), 0.64, m["gd_curtain"], segs=10, rings=6, scale=(1.25, 0.44, 0.35), col=col, parent=grp)

    # === ROOF & CEILING CUTAWAY GROUP (`cutaway_guide`) ===
    cut = add_empty("cutaway_guide", (0.0, 0.0, 0.0), col, grp)
    bunt_mats = [m["gd_sofa_pk"], m["lamu_yellow"], m["gd_blue_soft"], m["green_pill"], m["gd_curtain"]]
    add_bunting_garland("gd_int_bunt", (-7.3, 4.60, -10.0), (-0.7, 4.60, -12.4), sag=0.30, flag_count=12, cable_mat=m["stone_cream"], flag_mats=bunt_mats, flag_w=0.30, flag_h=0.36, col=col, parent=cut, add_bulbs=True, bulb_mat=m["lamp_glow"])
    for ci, clx in enumerate((-5.6, -2.4)):
        add_sphere(f"gd_cl_a_{ci}", (clx, 4.58, -11.0), 0.38, m["gd_cloud_glow"], segs=9, rings=6, scale=(1.35, 0.68, 0.8), col=col, parent=cut)
        add_sphere(f"gd_cl_b_{ci}", (clx - 0.32, 4.52, -11.0), 0.28, m["gd_cloud_glow"], segs=8, rings=5, scale=(1.1, 0.65, 0.75), col=col, parent=cut)
    # Triangular gable walls + pitched tan roof + yellow-blue mushroom-orb crest!
    add_gable_prism("gd_gable_f", (cx, y_top, z1), 7.50, 2.55, 0.34, m["wall_cream"], col, cut)
    add_gable_prism("gd_gable_b", (cx, y_top, z0), 7.50, 2.55, 0.34, m["wall_cream"], col, cut)
    slope_ang = math.atan2(2.55, 3.85)
    add_box("gd_roof_l", (cx - 2.02, y_top + 1.24, cz), (5.05, 0.28, 10.95), m["roof_tan"], col, cut, rot_xyz=(0, 0, slope_ang), bevel=0.04)
    add_box("gd_roof_r", (cx + 2.02, y_top + 1.24, cz), (5.05, 0.28, 10.95), m["roof_tan"], col, cut, rot_xyz=(0, 0, -slope_ang), bevel=0.04)
    add_box("gd_ridge", (cx, y_top + 2.64, cz), (0.38, 0.32, 11.10), m["wood_warm"], col, cut, bevel=0.04)
    add_box("gd_tiebeam", (cx, y_top + 0.08, z1 + 0.20), (7.60, 0.22, 0.18), m["wood_warm"], col, cut)
    # Iconic yellow-and-blue orb emblem centered on front gable!
    add_sphere("gd_orb_y", (cx, 5.75, z1 + 0.28), 0.70, m["lamu_yellow"], segs=14, rings=10, scale=(1.15, 0.85, 0.48), col=col, parent=cut)
    add_sphere("gd_orb_b", (cx, 6.00, z1 + 0.36), 0.56, m["sky_rail"], segs=12, rings=8, scale=(1.12, 0.50, 0.46), col=col, parent=cut)
    add_sphere("gd_orb_dot", (cx, 6.16, z1 + 0.54), 0.14, m["lamu_yellow"], segs=8, rings=6, col=col, parent=cut)

    # === SPACIOUS FURNISHED GUIDE HOUSE INTERIOR (floor y = 0.92) ===
    # Colorful circular woven rainbow rug + 6 widely spaced yellow mushroom stools (2.6m wide center aisle!)
    add_uv_disc("gd_woven_rug", (cx, y0 + 0.032, -10.6), 2.35, m["gd_rug"], segs=28, col=col, parent=grp)
    stool_pts = [(-5.75, -10.2), (-5.35, -11.6), (-5.65, -8.8), (-2.55, -11.6), (-2.25, -10.2), (-2.65, -8.8)]
    for si, (sx, sz) in enumerate(stool_pts):
        add_mushroom_stool(f"gd_stool_{si}", (sx, y0 + 0.02, sz), m["lamu_yellow"], m["gd_mush_o"], scale=0.72, col=col, parent=grp)

    # Raised sky-blue stage (y = 1.45, z in [-16.5, -14.1], x in [-6.6, -3.0]) + right steps
    add_box("gd_stage_b", (-4.80, y0 + 0.25, -15.30), (3.60, 0.50, 2.40), m["wood_warm"], col, grp, bevel=0.06)
    add_box("gd_stage_t", (-4.80, y0 + 0.53, -15.30), (3.68, 0.06, 2.46), m["gd_stage"], col, grp, bevel=0.03)
    for s in range(2):
        add_box(f"gd_st_step_{s}", (-2.80, y0 + 0.14 + s * 0.24, -14.35 - s * 0.52), (0.72, 0.24, 0.56), m["wood_warm"], col, grp)

    # Twin giant orange spotted lathe mushrooms flanking 热心蘑菇板 on back wall!
    mush_prof = [(0.16, 0.0), (0.68, 0.06), (0.76, 0.20), (0.60, 0.44), (0.34, 0.60), (0.04, 0.66)]
    for side, mx, tilt in (("L", -6.15, 0.12), ("R", -3.25, -0.14)):
        add_cyl(f"gd_mstem_{side}", (mx, y0 + 1.50, -16.10), 0.17, 2.35, m["gd_mush_stem"], verts=10, radius_top=0.14, col=col, parent=grp)
        add_lathe(f"gd_mcap_{side}", (mx, y0 + 2.60, -16.10), mush_prof, m["gd_mush_spot"], segs=14, col=col, parent=grp, rot_xyz=(0.10, 0, tilt))
    add_sign_plane("gd_mush_board", (-4.70, y0 + 2.25, z0 + 0.22), 2.50, 1.65, m["gd_board"], col=col, parent=grp)
    add_sign_plane("gd_medal_sign", (-1.65, y0 + 3.20, z0 + 0.24), 1.35, 0.66, m["gd_medal"], col=col, parent=grp)

    # Left-wall colorful bookcase + plush pink sofa
    add_box("gd_bc_body", (-7.20, y0 + 1.35, -12.20), (0.50, 2.80, 1.85), m["wood_warm"], col, grp)
    bk_mats = [m["red_bold"], m["gd_stage"], m["green_pill"], m["lamu_yellow"], m["gd_curtain"]]
    for bi in range(5):
        add_box(f"gd_book_{bi}", (-6.94, y0 + 1.45, -12.75 + bi * 0.28), (0.20, 0.44, 0.16), bk_mats[bi], col, grp)
    add_box("gd_sofa_l", (-6.98, y0 + 0.34, -9.00), (0.76, 0.42, 1.95), m["gd_sofa_pk"], col, grp, bevel=0.10)
    add_box("gd_sofa_lb", (-7.24, y0 + 0.72, -9.00), (0.24, 0.74, 1.95), m["gd_sofa_pk"], col, grp, bevel=0.08)

    # Jessie's Counter (-1.65, z=-13.00) + CLICKABLE Smiling Yellow Lamu Plush (`interact_guide_plush`)!
    add_box("gd_counter", (-1.65, y0 + 0.48, -13.00), (1.70, 0.96, 0.78), m["wood_warm"], col, grp, bevel=0.05)
    add_box("gd_ctop", (-1.65, y0 + 0.99, -13.00), (1.82, 0.10, 0.86), m["stone_cream"], col, grp, bevel=0.04)
    add_sign_plane("gd_plate_j", (-1.65, y0 + 0.68, -12.58), 0.92, 0.32, m["plate_jessie"], col=col, parent=grp)

    lp = add_empty("interact_guide_plush", (-1.60, y0 + 1.26, -13.02), col, grp, rot_y=-0.18)
    add_sphere("gd_lp_body", (0.0, 0.0, 0.0), 0.24, m["lamu_yellow"], segs=12, rings=9, scale=(1.04, 0.96, 1.0), col=col, parent=lp)
    for sx in (-0.08, 0.08):
        add_sphere(f"gd_lp_e_{sx:.2f}", (sx, 0.035, 0.20), 0.038, m["eye_black"], segs=7, rings=5, col=col, parent=lp)
        add_sphere(f"gd_lp_c_{sx:.2f}", (sx * 1.5, -0.04, 0.19), 0.044, m["cheek_pink"], segs=7, rings=5, scale=(1.2, 0.7, 0.5), col=col, parent=lp)
    add_sphere("gd_lp_smile", (0.0, -0.05, 0.215), 0.032, m["red_bold"], segs=7, rings=5, scale=(1.35, 0.7, 0.45), col=col, parent=lp)
    add_cyl("gd_lp_stem", (0.0, 0.23, 0.0), 0.02, 0.10, m["green_pill"], verts=6, col=col, parent=lp)
    add_sphere("gd_lp_lfl", (-0.09, 0.30, 0.02), 0.10, m["green_pill"], segs=7, rings=5, scale=(1.35, 0.52, 0.42), col=col, parent=lp, rot_xyz=(0, 0, 0.48))
    add_sphere("gd_lp_lfr", (0.09, 0.30, 0.02), 0.10, m["leaf2"], segs=7, rings=5, scale=(1.35, 0.52, 0.42), col=col, parent=lp, rot_xyz=(0, 0, -0.48))

    # CLICKABLE Striped Blue Baby Stroller (`interact_guide_stroller`) at (-1.45, y0, -9.20)!
    st = add_empty("interact_guide_stroller", (-1.45, y0 + 0.02, -9.20), col, grp, rot_y=-0.35)
    add_box("gd_st_body", (0.0, 0.46, 0.0), (0.72, 0.38, 0.90), m["gd_blue_soft"], col, st, bevel=0.10)
    add_sphere("gd_st_cush", (0.0, 0.70, 0.10), 0.32, m["gd_sofa_hi"], segs=10, rings=7, scale=(0.92, 0.42, 0.96), col=col, parent=st)
    add_cyl("gd_st_canopy", (0.0, 0.86, -0.22), 0.38, 0.74, m["gd_canopy"], verts=12, col=col, parent=st, rot_xyz=(0, 0, math.pi / 2.0))
    for wx in (-0.38, 0.38):
        for wz in (-0.32, 0.32):
            add_cyl(f"gd_stw_{wx:.1f}_{wz:.1f}", (wx, 0.18, wz), 0.17, 0.06, m["lamp_dark"], verts=10, col=col, parent=st, rot_xyz=(0, 0, math.pi / 2.0))
    add_cyl("gd_st_hbar", (0.0, 1.15, -0.62), 0.045, 0.72, m["gd_sofa_pk"], verts=8, col=col, parent=st, rot_xyz=(0, 0, math.pi / 2.0))


def build_mole_bank(m, col):
    """Center-right 摩尔银行 cleanly aligned at (3.5, 0.90, -9.8) with marble pilasters, flower urns & striped bench."""
    grp = add_empty("building_bank", (3.5, 0.90, -9.8), col, rot_y=0.0)
    add_box("bank_body", (0.0, 1.9, 0.0), (5.4, 3.8, 4.4), m["wood_warm"], col, grp, bevel=0.10)
    add_curved_shingle_roof("bank_lid", (0.0, 3.80, 0.0), 5.65, 2.42, 0.88, m["roof_red_shingle"], segs=14, col=col, parent=grp)
    add_box("bank_lid_trim", (0.0, 3.82, 2.28), (5.76, 0.26, 0.24), m["wood_light"], col, grp, bevel=0.04)

    for rx in (-2.55, -0.95, 0.95, 2.55):
        add_box(f"bank_rib_{rx:.1f}", (rx, 2.0, 2.18), (0.30, 3.88, 0.22), m["wood_light"], col, grp)
        for ry in (0.70, 1.85, 3.05):
            add_sphere(f"bank_riv_{rx:.1f}_{ry}", (rx, ry, 2.32), 0.065, m["gold"], segs=7, rings=5, col=col, parent=grp)

    for px in (-1.52, 1.52):
        add_box(f"bank_pil_b_{px:.1f}", (px, 0.22, 2.26), (0.46, 0.44, 0.28), m["marble_gold"], col, grp)
        add_cyl(f"bank_pil_s_{px:.1f}", (px, 1.24, 2.26), 0.15, 1.68, m["marble_gold"], verts=10, col=col, parent=grp)
        add_box(f"bank_pil_c_{px:.1f}", (px, 2.12, 2.26), (0.44, 0.20, 0.28), m["gold"], col, grp)

    add_cyl("bank_coin_rim", (0.0, 3.88, 2.38), 0.86, 0.20, m["gold"], verts=24, col=col, parent=grp, rot_xyz=(math.pi / 2.0, 0, 0))
    add_cyl("bank_coin_in", (0.0, 3.88, 2.52), 0.66, 0.08, m["red_bold"], verts=20, col=col, parent=grp, rot_xyz=(math.pi / 2.0, 0, 0))
    add_star_3d("bank_coin_star", (0.0, 3.88, 2.66), 0.44, m["lamu_yellow"], col, grp)

    add_box("bank_sign_back", (0.0, 2.38, 2.48), (3.46, 1.06, 0.12), m["wood_dark"], col, grp)
    add_sign_plane("bank_sign", (0.0, 2.38, 2.57), 3.34, 0.96, m["sig_bank"], col=col, parent=grp)

    for i in range(3):
        add_star_3d(f"bank_star_{i}", (-2.80, 1.85 + i * 0.75, 2.28), 0.32, m["red_bold"], col, grp)

    add_arch_door("bank_door", (0.0, 0.0, 2.22), 2.24, 2.22, m["stone_cream"], m["glass_cyan"], m["silver"], col, grp)
    add_arch_molding("bank_door_mold", (0.0, 0.0, 2.28), 2.28, 1.48, 0.74, 0.20, 0.16, m["marble_gold"], segs=10, col=col, parent=grp)

    urn_prof = [(0.32, 0.0), (0.28, 0.12), (0.15, 0.26), (0.19, 0.38), (0.35, 0.62), (0.30, 0.76), (0.35, 0.84)]
    for side, ux in (("L", -2.06), ("R", 2.06)):
        add_lathe(f"bank_urn_{side}", (ux, 0.0, 2.65), urn_prof, m["stone_cream"], segs=12, col=col, parent=grp)
        add_leaf_cluster(f"bank_urn_lf_{side}", (ux, 0.90, 2.65), 8, (0.30, 0.20, 0.30), 0.22, m["leaf1"], col=col, parent=grp, seed=70 + (0 if side == "L" else 1))

    add_box("bank_bench", (1.80, 0.38, 3.55), (1.72, 0.50, 0.76), m["stripe_yellow"], col, grp, bevel=0.05, rot_y=0.18)
    add_box("bank_bench_top", (1.80, 0.65, 3.55), (1.80, 0.14, 0.82), m["red_bold"], col, grp, bevel=0.03, rot_y=0.18)


def build_rescue_clinic(m, col):
    """Small white annex 爱心救治室 at (9.3, 0.35, -5.4) with CLICKABLE Smiling Yellow Lamu (`interact_clinic_lamu`)!"""
    grp = add_empty("building_clinic", (9.3, 0.35, -5.4), col, rot_y=0.0)
    add_box("clinic_body", (0.0, 1.55, 0.0), (2.6, 3.1, 2.6), m["stucco_white"], col, grp, bevel=0.10)
    add_box("clinic_trim", (0.0, 0.22, 0.0), (2.72, 0.44, 2.72), m["sky_rail"], col, grp)
    add_box("clinic_roof_w", (0.0, 3.25, 0.0), (2.84, 0.48, 2.84), m["stucco_white"], col, grp, bevel=0.06)
    add_cross_3d("clinic_cross", (0.0, 3.72, 0.42), 1.28, m["red_bold"], col, grp)

    # Pill capsules + CLICKABLE Smiling Yellow Lamu head (`interact_clinic_lamu`)!
    add_sphere("clinic_pill_l", (-0.42, 2.38, 1.34), 0.38, m["green_pill"], segs=10, rings=8, scale=(1.12, 0.72, 0.46), col=col, parent=grp)
    add_sphere("clinic_pill_r", (0.42, 2.38, 1.34), 0.38, m["red_bold"], segs=10, rings=8, scale=(1.12, 0.72, 0.46), col=col, parent=grp)
    lamu_g = add_empty("interact_clinic_lamu", (0.0, 2.34, 1.52), col, grp)
    add_sphere("clinic_lamu_head", (0.0, 0.0, 0.0), 0.45, m["lamu_yellow"], segs=14, rings=10, scale=(1.08, 0.96, 0.62), col=col, parent=lamu_g)
    for sx in (-0.15, 0.15):
        add_sphere(f"clinic_le_{sx:.2f}", (sx, 0.06, 0.24), 0.070, m["eye_black"], segs=8, rings=6, scale=(0.88, 1.18, 0.6), col=col, parent=lamu_g)
        add_sphere(f"clinic_lh_{sx:.2f}", (sx + 0.024, 0.10, 0.275), 0.025, m["stucco_white"], segs=6, rings=5, col=col, parent=lamu_g)
        add_sphere(f"clinic_lch_{sx:.2f}", (sx * 1.55, -0.07, 0.21), 0.075, m["cheek_pink"], segs=7, rings=5, scale=(1.2, 0.72, 0.45), col=col, parent=lamu_g)
    add_sphere("clinic_lsmile", (0.0, -0.10, 0.25), 0.060, m["red_bold"], segs=7, rings=5, scale=(1.35, 0.78, 0.45), col=col, parent=lamu_g)
    add_cyl("clinic_lstem", (0.0, 0.43, 0.02), 0.030, 0.16, m["leaf1"], verts=7, col=col, parent=lamu_g)
    add_sphere("clinic_lleaf_l", (-0.15, 0.55, 0.04), 0.17, m["leaf1"], segs=8, rings=6, scale=(1.35, 0.55, 0.42), col=col, parent=lamu_g, rot_xyz=(0, 0, 0.48))
    add_sphere("clinic_lleaf_r", (0.15, 0.55, 0.04), 0.17, m["leaf2"], segs=8, rings=6, scale=(1.35, 0.55, 0.42), col=col, parent=lamu_g, rot_xyz=(0, 0, -0.48))

    add_arch_door("clinic_door", (0.0, 0.0, 1.32), 1.30, 1.82, m["green_pill"], m["wood_warm"], m["gold"], col, grp)
    add_arch_molding("clinic_door_mold", (0.0, 0.0, 1.36), 1.34, 1.22, 0.42, 0.14, 0.12, m["green_pill"], segs=9, col=col, parent=grp)
    add_box("clinic_mat", (0.0, 0.03, 1.96), (1.38, 0.05, 0.88), m["purple_mat"], col, grp)
    add_sphere("clinic_paw", (0.0, 0.07, 1.96), 0.20, m["stucco_white"], segs=9, rings=6, scale=(1.1, 0.2, 0.9), col=col, parent=grp)


def build_heart_church(m, col):
    """Grand Spacious Hollow Furnished 爱心教堂: sanctuary x in [11.6, 22.8] (11.2m W), z in [-20.0, -4.4] (15.6m D), floor y = 0.35."""
    grp = add_empty("building_church", (0.0, 0.0, 0.0), col)
    y0 = 0.35
    y_top = 6.35
    x0, x1 = 11.6, 22.8
    z0, z1 = -20.0, -4.4
    cx = (x0 + x1) * 0.5  # 17.2
    cz = (z0 + z1) * 0.5  # -12.2
    t = 0.40

    # Cream sanctuary tile floor + wide red-gold central aisle carpet stretching cleanly to the open sanctuary!
    add_floor_plane("ch_int_floor", (cx, y0 + 0.022, cz), x1 - x0, z1 - z0, m["ch_tile"], col, grp)
    add_floor_plane("ch_aisle_carpet", (cx, y0 + 0.036, -9.2), 2.80, 9.6, m["ch_carpet"], col, grp)
    # Outdoor red carpet welcome runner stretching cleanly from front doors out to z = -1.2
    add_box("ch_ext_carpet", (cx, y0 + 0.022, -2.8), (2.75, 0.044, 3.35), m["carpet_red"], col, grp)
    for sx in (cx - 1.44, cx + 1.44):
        add_box(f"ch_ext_cgold_{sx:.1f}", (sx, y0 + 0.026, -2.8), (0.14, 0.048, 3.35), m["gold"], col, grp)

    # 4 REAL HOLLOW CATHEDRAL WALLS with grand double-door & 11 translucent stained-glass cutouts!
    # Front wall (z = -4.4): entrance [15.85, 18.55] (y0..3.40), 2 arched lancet windows [12.60, 14.10] & [20.30, 21.80]
    add_wall_z(
        "ch_wall_front", x0 - t * 0.5, x1 + t * 0.5, z1, y0, y_top, t,
        openings=[(12.60, 14.10, 1.90, 4.50), (15.85, 18.55, y0, 3.40), (20.30, 21.80, 1.90, 4.50)],
        mat_ext=m["stucco_white"], mat_int=m["ch_wall"], ext_dir=1, col=col, parent=grp,
    )
    # Left side wall (x = 11.6): 3 tall arched translucent stained-glass windows along the 15.6m nave!
    add_wall_x(
        "ch_wall_left", x0, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t,
        openings=[(-16.30, -14.50, 1.90, 4.85), (-12.70, -10.90, 1.90, 4.85), (-9.10, -7.30, 1.90, 4.85)],
        mat_ext=m["stucco_white"], mat_int=m["ch_wall"], ext_dir=-1, col=col, parent=grp,
    )
    # Right side wall (x = 22.8): 3 tall arched stained-glass windows overlooking the Flowing River & Arched Bridge!
    add_wall_x(
        "ch_wall_right", x1, z0 + t * 0.5, z1 - t * 0.5, y0, y_top, t,
        openings=[(-16.30, -14.50, 1.90, 4.85), (-12.70, -10.90, 1.90, 4.85), (-9.10, -7.30, 1.90, 4.85)],
        mat_ext=m["stucco_white"], mat_int=m["ch_wall"], ext_dir=1, col=col, parent=grp,
    )
    # Back apse wall (z = -20.0): 3 grand iconic translucent stained-glass cathedral windows!
    add_wall_z(
        "ch_wall_back", x0 - t * 0.5, x1 + t * 0.5, z0, y0, y_top, t,
        openings=[(12.80, 14.80, 1.90, 5.25), (15.95, 18.45, 1.90, 5.65), (19.60, 21.60, 1.90, 5.25)],
        mat_ext=m["stucco_white"], mat_int=m["ch_wall"], ext_dir=-1, col=col, parent=grp,
    )

    # Sky-blue exterior plinth bands along outer tower bases & walls (skipping doorway!)
    add_box("ch_plinth_fl", (13.65, y0 + 0.34, z1 + 0.22), (4.25, 0.68, 0.24), m["sky_rail"], col, grp)
    add_box("ch_plinth_fr", (20.75, y0 + 0.34, z1 + 0.22), (4.25, 0.68, 0.24), m["sky_rail"], col, grp)
    add_box("ch_plinth_l", (x0 - 0.22, y0 + 0.34, cz), (0.20, 0.68, 16.0), m["sky_rail"], col, grp)
    add_box("ch_plinth_r", (x1 + 0.22, y0 + 0.34, cz), (0.20, 0.68, 16.0), m["sky_rail"], col, grp)

    # Projecting stepped stone corner buttresses framing clean white cathedral facade
    for side, bx in (("L", x0 - 0.34), ("R", x1 + 0.34)):
        add_box(f"ch_but_lo_{side}", (bx, y0 + 1.50, z1 + 0.10), (0.54, 3.00, 0.70), m["stone_cream"], col, grp, bevel=0.04)
        add_box(f"ch_but_hi_{side}", (bx + (0.06 if side == "L" else -0.06), y0 + 3.95, z1 + 0.10), (0.38, 1.95, 0.54), m["stone_cream"], col, grp)
        add_box(f"ch_but_cap_{side}", (bx, y0 + 3.02, z1 + 0.10), (0.60, 0.14, 0.76), m["stone_cap"], col, grp)

    # Small decorative red-roofed sacristy alcove tucked cleanly at front-right corner (z in [-6.7, -4.5], clear of windows & river curb!)
    add_box("ch_apse_body", (23.60, y0 + 1.30, -5.60), (1.35, 2.60, 2.15), m["wall_tan"], col, grp, bevel=0.06)
    add_curved_shingle_roof("ch_apse_roof", (23.60, y0 + 2.60, -5.60), 1.55, 1.25, 0.75, m["roof_red_shingle"], segs=12, col=col, parent=grp)
    add_cross_3d("ch_apse_cross", (23.60, y0 + 4.10, -5.60), 0.95, m["stucco_white"], col, grp)

    # Grand Double Hinged Oak Swinging Doors (`anim_door_church_L`, `anim_door_church_R`)!
    add_arch_molding("ch_door_mold", (cx, y0, z1 + 0.22), 2.74, 2.98, 0.72, 0.28, 0.22, m["stone_cream"], segs=12, col=col, parent=grp)
    add_hinged_door("anim_door_church_L", (15.90, y0, z1), 1.28, 2.98, "left", m["wood_dark"], m["wood_warm"], m["gold"], thickness=0.12, col=col, parent=grp)
    add_hinged_door("anim_door_church_R", (18.50, y0, z1), 1.28, 2.98, "right", m["wood_dark"], m["wood_warm"], m["gold"], thickness=0.12, col=col, parent=grp)

    # Silver Belfry Arch + Animated & CLICKABLE Golden Church Bell (`anim_church_bell` -> `interact_church_bell`)!
    add_arch_molding("ch_belfry_stone", (cx, 5.45, z1 + 0.08), 2.45, 1.25, 0.96, 0.32, 0.22, m["stone_cream"], segs=10, col=col, parent=grp)
    add_cyl("ch_bell_bar", (cx, 7.05, z1 + 0.12), 0.11, 3.10, m["silver"], verts=10, col=col, parent=grp, rot_xyz=(0, 0, math.pi / 2.0))
    add_arch_molding("ch_bell_arch", (cx, 6.98, z1 + 0.12), 2.30, 0.16, 1.15, 0.18, 0.14, m["silver"], segs=10, col=col, parent=grp)
    add_sphere("ch_bell_finial", (cx, 8.42, z1 + 0.12), 0.22, m["silver"], segs=10, rings=7, col=col, parent=grp)
    add_cyl("ch_bell_spire", (cx, 8.76, z1 + 0.12), 0.10, 0.54, m["silver"], verts=8, radius_top=0.01, col=col, parent=grp)

    bell_piv = add_empty("anim_church_bell", (cx, 7.02, z1 + 0.12), col, grp)
    bell_int = add_empty("interact_church_bell", (0.0, 0.0, 0.0), col, bell_piv)
    bell_prof = [(0.98, -1.46), (0.86, -1.22), (0.64, -0.76), (0.48, -0.32), (0.32, -0.05), (0.10, 0.02)]
    add_lathe("bell_body", (0.0, 0.0, 0.0), bell_prof, m["gold"], segs=18, col=col, parent=bell_int)
    add_torus("bell_rim", (0.0, -1.44, 0.0), 0.96, 0.11, m["gold"], major_seg=18, minor_seg=7, col=col, parent=bell_int)
    add_sphere("bell_clapper", (0.0, -1.60, 0.0), 0.24, m["wood_dark"], segs=9, rings=7, col=col, parent=bell_int)

    # 11 Translucent See-Through Stained-Glass Cathedral Windows!
    for side, wx in (("FL", 13.35), ("FR", 21.05)):
        add_clear_window(f"ch_win_{side}", (wx, 3.20, z1), 1.50, 2.60, m["wood_dark"], m["tower_lancet"], mullions=(1, 2), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp, textured_glass=True)
        add_arch_molding(f"ch_wmold_{side}", (wx, 1.90, z1 + 0.22), 1.54, 2.00, 0.66, 0.18, 0.15, m["stone_cream"], segs=10, col=col, parent=grp)
    for side, wx in (("L", x0), ("R", x1)):
        for wi, wz in enumerate((-15.40, -11.80, -8.20)):
            add_clear_window(f"ch_swin_{side}_{wi}", (wx, 3.375, wz), 1.80, 2.95, m["wood_dark"], m["sg_side_trans"], rot_y=math.pi / 2.0, mullions=(1, 2), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp, textured_glass=True)
    # 3 Grand Back Apse stained-glass windows
    add_clear_window("ch_apse_c", (cx, 3.775, z0), 2.50, 3.75, m["wood_dark"], m["sg_center_trans"], mullions=(0, 0), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp, textured_glass=True)
    add_arch_molding("ch_apse_cm", (cx, 1.90, z0 + 0.22), 2.54, 3.00, 0.84, 0.22, 0.20, m["stone_cream"], segs=10, col=col, parent=grp)
    for side, wx in (("L", 13.80), ("R", 20.60)):
        add_clear_window(f"ch_apse_{side}", (wx, 3.575, z0), 2.00, 3.35, m["wood_dark"], m["sg_side_trans"], mullions=(0, 0), depth=t + 0.04, sill_mat=m["stone_cream"], col=col, parent=grp, textured_glass=True)
        add_arch_molding(f"ch_apse_m_{side}", (wx, 1.90, z0 + 0.22), 2.04, 2.70, 0.72, 0.20, 0.18, m["stone_cream"], segs=9, col=col, parent=grp)

    # Twin golden glowing lantern posts flanking the front red carpet!
    for side, lx in (("L", 15.10), ("R", 19.30)):
        add_streetlamp(f"ch_carpet_lamp_{side}", (lx, y0, -1.45), m["gold"], m["lamp_glow"], height=2.55, scale=0.88, col=col, parent=grp, accent_mat=m["wood_dark"])

    # === ROOF, SPIRES & CEILING TRUSSES CUTAWAY GROUP (`cutaway_church`) ===
    cut = add_empty("cutaway_church", (0.0, 0.0, 0.0), col, grp)
    # Twin iconic scalloped green-shingled spires + red crosses rising above front tower corners!
    tower_roof_prof = [(2.35, 0.0), (2.18, 0.26), (1.84, 0.76), (1.42, 1.54), (0.98, 2.34), (0.50, 3.06), (0.16, 3.48), (0.01, 3.60)]
    for side, tx in (("L", 13.35), ("R", 21.05)):
        add_box(f"ch_tcap_{side}", (tx, 6.85, -4.85), (3.35, 1.05, 2.95), m["stucco_white"], col, cut)
        add_box(f"ch_teave_{side}", (tx, 7.45, -4.85), (3.65, 0.32, 3.25), m["roof_green"], col, cut, bevel=0.05)
        add_lathe(f"ch_troof_{side}", (tx, 7.54, -4.85), tower_roof_prof, m["roof_green_shingle"], segs=12, col=col, parent=cut, smooth=False, uv_tiles=(2.2, 1.6))
        add_cross_3d(f"ch_cross_{side}", (tx, 11.75, -4.85), 1.48, m["red_bold"], col, cut)
    # Pitched red-shingled sanctuary nave roof + gables + golden ridge + interior Gothic ceiling ribs!
    add_gable_prism("ch_nave_gf", (cx, y_top, z1), 11.6, 3.40, 0.40, m["stucco_white"], col, cut)
    add_gable_prism("ch_nave_gb", (cx, y_top, z0), 11.6, 3.40, 0.40, m["stucco_white"], col, cut)
    nave_ang = math.atan2(3.40, 5.95)
    add_box("ch_nave_rl", (cx - 3.12, y_top + 1.68, cz), (7.45, 0.32, 16.6), m["roof_red_shingle"], col, cut, rot_xyz=(0, 0, nave_ang), bevel=0.04)
    add_box("ch_nave_rr", (cx + 3.12, y_top + 1.68, cz), (7.45, 0.32, 16.6), m["roof_red_shingle"], col, cut, rot_xyz=(0, 0, -nave_ang), bevel=0.04)
    add_box("ch_nave_ridge", (cx, y_top + 3.48, cz), (0.42, 0.34, 16.8), m["gold"], col, cut)
    add_cross_3d("ch_nave_cross", (cx, y_top + 4.45, -19.8), 1.40, m["gold"], col, cut)
    for zi, rz in enumerate((-16.2, -13.0, -9.8, -6.6)):
        add_arch_molding(f"ch_ceil_rib_{zi}", (cx, 5.65, rz), 10.6, 0.22, 1.35, 0.30, 0.26, m["wood_dark"], segs=12, col=col, parent=cut)

    # === GRAND SPACIOUS SANCTUARY INTERIOR (floor y = 0.37) ===
    # Fluted stone columns framing the apse + oval Lamu medallions
    col_prof = [(0.34, 0.0), (0.34, 5.6), (0.38, 5.8)]
    for side, px in (("L", 12.35), ("R", 22.05)):
        add_lathe(f"ch_col_{side}", (px, y0, -17.2), col_prof, m["stone_cream"], segs=14, col=col, parent=grp, rib_amp=0.04, rib_count=8)
        add_cyl(f"ch_col_b_{side}", (px, y0 + 0.20, -17.2), 0.48, 0.40, m["gold"], verts=12, col=col, parent=grp)
        add_sign_plane(f"ch_lmed_{side}", (px + (0.24 if side == "L" else -0.24), y0 + 3.75, -16.80), 0.88, 1.04, m["ch_lamu_med"], rot_y=(0.30 if side == "L" else -0.30), col=col, parent=grp)

    # Raised semi-circular crimson altar dais pushed cleanly back to z = -17.0 (radius 3.15m -> front edge at z = -13.85!)
    add_cyl("ch_altar_stage", (cx, y0 + 0.275, -17.0), 3.15, 0.55, m["ch_crimson"], verts=28, col=col, parent=grp)
    add_torus("ch_altar_trim", (cx, y0 + 0.54, -17.0), 3.15, 0.068, m["gold"], major_seg=28, minor_seg=6, col=col, parent=grp)
    # Twin golden altar steps at front-left & front-right of dais (z = -14.25 .. -13.45 -> 3.25m clear sanctuary floor before front pew!)
    for side, sx in (("L", 14.40), ("R", 20.00)):
        for s in range(2):
            add_box(f"ch_astep_{side}_{s}", (sx, y0 + 0.14 + s * 0.24, -13.75 - s * 0.50), (1.35, 0.24, 0.56), m["gold"], col, grp)

    # White marble altar table + gold cloth + golden cross + 2 candelabra
    y_dais = 0.90
    add_box("ch_altar_base", (cx, y_dais + 0.40, -16.85), (2.15, 0.80, 0.95), m["ch_marble"], col, grp, bevel=0.05)
    add_box("ch_altar_top", (cx, y_dais + 0.86, -16.85), (2.52, 0.16, 1.18), m["ch_marble"], col, grp, bevel=0.04)
    add_box("ch_altar_cloth", (cx, y_dais + 0.76, -16.32), (1.68, 0.44, 0.06), m["gold"], col, grp)
    add_cross_3d("ch_altar_cross", (cx, y_dais + 1.75, -18.25), 1.50, m["gold"], col, grp)
    for side, cax in (("L", 15.65), ("R", 18.75)):
        add_cyl(f"ch_cand_s_{side}", (cax, y_dais + 0.62, -17.10), 0.075, 1.24, m["gold"], verts=8, col=col, parent=grp)
        add_box(f"ch_cand_b_{side}", (cax, y_dais + 1.24, -17.10), (0.56, 0.05, 0.05), m["gold"], col, grp)
        for bx in (-0.24, 0.0, 0.24):
            add_cyl(f"ch_cw_{side}_{bx:.2f}", (cax + bx, y_dais + 1.38, -17.10), 0.038, 0.24, m["ch_wax"], verts=7, col=col, parent=grp)
            add_sphere(f"ch_cf_{side}_{bx:.2f}", (cax + bx, y_dais + 1.56, -17.10), 0.075, m["lamp_glow"], segs=7, rings=5, col=col, parent=grp)

    # Carved wooden lectern + open Bible (stage left)
    add_cyl("ch_lec_pole", (14.95, y_dais + 0.46, -17.55), 0.14, 0.92, m["ch_pew"], verts=10, col=col, parent=grp)
    add_box("ch_lec_top", (14.95, y_dais + 0.96, -17.55), (0.80, 0.08, 0.56), m["ch_pew"], col, grp, rot_xyz=(0.35, 0, 0))
    add_box("ch_bible", (14.95, y_dais + 1.03, -17.55), (0.68, 0.06, 0.46), m["ch_marble"], col, grp, rot_xyz=(0.35, 0, 0))

    # CLICKABLE Ornate White Heart Donation Chest (`interact_church_chest`) on stage right!
    chest = add_empty("interact_church_chest", (19.45, y_dais, -17.45), col, grp)
    add_box("ch_chest_b", (0.0, 0.34, 0.0), (0.98, 0.68, 0.74), m["stucco_white"], col, chest, bevel=0.05)
    add_cyl("ch_chest_lid", (0.0, 0.68, 0.0), 0.37, 1.02, m["stucco_white"], verts=12, col=col, parent=chest, rot_xyz=(0, 0, math.pi / 2.0))
    bpy.data.objects["ch_chest_lid"].scale = (0.55, 1.0, 1.0)
    add_box("ch_chest_gl", (-0.38, 0.42, 0.0), (0.08, 0.78, 0.78), m["gold"], col, chest)
    add_box("ch_chest_gr", (0.38, 0.42, 0.0), (0.08, 0.78, 0.78), m["gold"], col, chest)
    add_heart_3d("ch_chest_heart", (0.0, 0.44, 0.40), 0.40, m["red_bold"], col, chest)

    # 6 Spacious Carved Wooden Pews (3 left at x=13.75, 3 right at x=20.65; HUGE 4.30m center aisle & 3.25m open sanctuary floor before altar!)
    for side, px in (("L", 13.75), ("R", 20.65)):
        for i, pz in enumerate((-10.2, -8.3, -6.4)):
            add_box(f"ch_pew_s_{side}_{i}", (px, y0 + 0.42, pz), (2.60, 0.14, 0.64), m["ch_pew"], col, grp, bevel=0.03)
            add_box(f"ch_pew_b_{side}_{i}", (px, y0 + 0.80, pz + 0.27), (2.60, 0.74, 0.12), m["wood_dark"], col, grp, bevel=0.03)
            for lx in (-1.22, 1.22):
                add_box(f"ch_pew_l_{side}_{i}_{lx:.1f}", (px + lx, y0 + 0.42, pz), (0.14, 0.84, 0.72), m["wood_dark"], col, grp)
                add_sphere(f"ch_pew_k_{side}_{i}_{lx:.1f}", (px + lx, y0 + 1.26, pz + 0.27), 0.10, m["gold"], segs=7, rings=5, col=col, parent=grp)

    # CLICKABLE Golden Cathedral Chandelier (`interact_church_chandelier`) hanging grandly above central nave!
    chand = add_empty("interact_church_chandelier", (cx, 5.05, -10.2), col, grp)
    add_cyl("ch_ch_rod", (0, 0.72, 0), 0.05, 1.44, m["gold"], verts=8, col=col, parent=chand)
    add_sphere("ch_ch_hub", (0, 0.0, 0), 0.25, m["gold"], segs=10, rings=7, col=col, parent=chand)
    add_torus("ch_ch_ring", (0, 0.04, 0), 1.30, 0.06, m["gold"], major_seg=22, minor_seg=6, col=col, parent=chand)
    for ci in range(6):
        ang = ci * math.tau / 6.0
        px, pz = math.cos(ang) * 1.30, math.sin(ang) * 1.30
        add_box(f"ch_ch_sp_{ci}", (px * 0.5, 0.04, pz * 0.5), (1.30, 0.045, 0.045), m["gold"], col, chand, rot_y=-ang)
        add_cyl(f"ch_ch_wax_{ci}", (px, 0.24, pz), 0.048, 0.26, m["ch_wax"], verts=7, col=col, parent=chand)
        add_sphere(f"ch_ch_flm_{ci}", (px, 0.44, pz), 0.095, m["lamp_glow"], segs=7, rings=5, col=col, parent=chand)

    # 3 Animated Translucent Golden Sunbeam Shafts (`anim_sunbeam_0/1/2`) streaming from apse stained glass!
    add_sunbeam_shaft("anim_sunbeam_0", (13.80, 4.95, -19.55), (15.10, y_dais + 0.05, -15.40), 1.15, 1.75, m["ch_sunbeam"], col=col, parent=grp)
    add_sunbeam_shaft("anim_sunbeam_1", (17.20, 5.20, -19.60), (17.20, y_dais + 0.05, -14.80), 1.50, 2.25, m["ch_sunbeam"], col=col, parent=grp)
    add_sunbeam_shaft("anim_sunbeam_2", (20.60, 4.95, -19.55), (19.30, y_dais + 0.05, -15.40), 1.15, 1.75, m["ch_sunbeam"], col=col, parent=grp)


def build_wishing_pool(m, col):
    """Wishing Pool (-9.6, 0.0, 8.0) with CLICKABLE Mole statue (`interact_fountain`), animated water (`anim_pool_water`) & bottles!"""
    grp = add_empty("landmark_wishing_pool", (-9.6, 0.0, 8.0), col)
    add_cyl("pool_bed", (0.4, 0.02, 0.45), 3.35, 0.05, m["roof_blue"], verts=28, col=col, parent=grp)
    bpy.data.objects["pool_bed"].scale = (1.36, 0.92, 1.0)
    # Named `anim_pool_water` with clean circular UVs so world.js upgrades it to animated GLSL water!
    pw = add_uv_disc("anim_pool_water", (0.4, 0.21, 0.45), 3.40, m["water"], segs=32, col=col, parent=grp)
    pw.scale = (1.36, 0.92, 1.0)
    pw.visible_shadow = False
    add_torus("pool_rim", (0.4, 0.25, 0.45), 3.48, 0.34, m["stone_cream"], major_seg=32, minor_seg=10, col=col, parent=grp)
    bpy.data.objects["pool_rim"].scale = (1.36, 0.92, 1.0)

    # CLICKABLE Stone Mole Statue & Fountain Jet (`interact_fountain`)!
    fnt = add_empty("interact_fountain", (0.0, 0.0, 0.0), col, grp)
    st = add_empty("pool_mole_statue", (-1.35, 0.15, -0.25), col, fnt, rot_y=0.35)
    ped_prof = [(0.78, 0.0), (0.74, 0.16), (0.54, 0.34), (0.46, 0.56), (0.66, 0.72), (0.62, 0.82)]
    add_lathe("statue_pedestal", (0, 0, 0), ped_prof, m["stone_cream"], segs=16, col=col, parent=st, rib_amp=0.05, rib_count=10)
    add_sphere("statue_torso", (0.0, 1.32, 0.0), 0.64, m["stucco_white"], segs=14, rings=10, scale=(1.05, 0.92, 0.96), col=col, parent=st)
    for sx in (-0.54, 0.54):
        add_sphere(f"statue_arm_{sx:.2f}", (sx, 1.36, 0.34), 0.22, m["stucco_white"], segs=9, rings=7, scale=(0.85, 0.90, 1.35), col=col, parent=st, rot_xyz=(0.25, sx * -0.45, 0))
    basin_prof = [(0.16, 0.0), (0.36, 0.10), (0.44, 0.26), (0.38, 0.28), (0.30, 0.14)]
    add_lathe("statue_basin", (0.0, 1.18, 0.62), basin_prof, m["stone_cream"], segs=12, col=col, parent=st)
    add_sphere("statue_head", (0.0, 2.18, 0.02), 0.58, m["stucco_white"], segs=16, rings=12, scale=(1.02, 0.98, 0.98), col=col, parent=st)
    add_sphere("statue_nose", (0.0, 2.08, 0.60), 0.23, m["stone_cream"], segs=12, rings=8, scale=(1.42, 0.88, 0.95), col=col, parent=st)
    for sx in (-0.22, 0.22):
        add_sphere(f"statue_eye_{sx:.2f}", (sx, 2.26, 0.52), 0.065, m["stone_mid"], segs=8, rings=6, col=col, parent=st)
    add_torus("statue_mask", (0.0, 2.40, 0.02), 0.52, 0.125, m["mask_blue"], major_seg=18, minor_seg=8, col=col, parent=st, rot_x=0.16)
    add_sphere("statue_cap_top", (0.0, 2.52, -0.02), 0.48, m["mask_blue"], segs=14, rings=8, scale=(1.0, 0.56, 0.98), col=col, parent=st)
    add_sphere("statue_knot", (-0.48, 2.34, -0.26), 0.14, m["mask_blue"], segs=8, rings=6, col=col, parent=st)
    add_box("statue_tail1", (-0.66, 2.02, -0.38), (0.18, 0.64, 0.09), m["mask_blue"], col, st, rot_xyz=(0.22, 0.35, 0.42))
    add_box("statue_tail2", (-0.44, 1.94, -0.48), (0.16, 0.52, 0.09), m["mask_blue"], col, st, rot_xyz=(0.32, 0.15, 0.18))

    # Shimmering central fountain water jet (`anim_fountain_jet`) inside `interact_fountain`!
    jet = add_empty("anim_fountain_jet", (0.45, 0.22, 0.45), col, fnt)
    jet_prof = [(0.36, 0.0), (0.20, 0.28), (0.14, 0.85), (0.18, 1.42), (0.46, 1.72), (0.72, 1.62), (0.58, 1.46), (0.24, 1.56), (0.04, 1.78)]
    jmesh = add_lathe("fountain_jet_plume", (0, 0, 0), jet_prof, m["fountain_water"], segs=14, col=col, parent=jet, rib_amp=0.12, rib_count=8)
    jmesh.visible_shadow = False
    for di, (dx, dy, dz, dr) in enumerate(((0.32, 1.85, 0.18, 0.11), (-0.28, 1.92, -0.14, 0.10), (0.04, 2.06, -0.22, 0.09))):
        ds = add_sphere(f"fountain_drop_{di}", (dx, dy, dz), dr, m["water_ripple"], segs=7, rings=5, col=col, parent=jet)
        ds.visible_shadow = False

    # 2 concentric animated water ripple rings (`anim_ripple_0`, `anim_ripple_1`)
    for ri, (rr, ry) in enumerate(((0.85, 0.238), (1.52, 0.235))):
        r_piv = add_empty(f"anim_ripple_{ri}", (0.45, ry, 0.45), col, grp)
        r_tor = add_torus(f"ripple_ring_{ri}", (0, 0, 0), rr, 0.055, m["water_ripple"], major_seg=24, minor_seg=6, col=col, parent=r_piv)
        r_tor.scale = (1.0, 1.0, 0.16)
        r_tor.visible_shadow = False

    # Fluted urn with 4 glowing stars
    urn = add_empty("pool_urn", (2.25, 0.15, 0.55), col, grp)
    urn_prof = [(0.56, 0.0), (0.50, 0.16), (0.28, 0.36), (0.34, 0.52), (0.68, 0.82), (0.72, 1.06), (0.44, 1.26), (0.52, 1.38), (0.40, 1.44)]
    add_lathe("urn_fluted", (0, 0, 0), urn_prof, m["wall_cream"], segs=16, col=col, parent=urn, rib_amp=0.07, rib_count=8)
    add_star_3d("urn_star_r", (-0.62, 1.55, 0.25), 0.26, m["star_r"], col, urn)
    add_star_3d("urn_star_b", (0.62, 1.62, 0.15), 0.26, m["star_b"], col, urn)
    add_star_3d("urn_star_g", (-0.32, 1.98, -0.25), 0.24, m["star_g"], col, urn)
    add_star_3d("urn_star_y", (0.35, 2.08, 0.20), 0.28, m["star_y"], col, urn)

    # 3 floating glass wishing bottles (EXACT NAMES anim_bottle_1..3!)
    for bname, bpos, bmat, brot in (
        ("anim_bottle_1", (0.25, 0.30, 1.65), m["bottle_blue"], 0.45),
        ("anim_bottle_2", (-1.95, 0.30, 1.45), m["bottle_blue"], -0.35),
        ("anim_bottle_3", (1.45, 0.30, 2.05), m["bottle_pink"], 0.85),
    ):
        bp = add_empty(bname, bpos, col, grp, rot_y=brot)
        add_cyl(f"{bname}_body", (0, 0.08, 0), 0.20, 0.62, bmat, verts=12, col=col, parent=bp, rot_xyz=(math.pi / 2.0, 0, 0.3))
        add_cyl(f"{bname}_neck", (0, 0.16, 0.36), 0.09, 0.20, m["wood_light"], verts=8, col=col, parent=bp, rot_xyz=(math.pi / 2.0, 0, 0.3))


def build_pumpkin_stand(m, col):
    """Bottom-right Pumpkin Race Stand (8.6, 0.0, 8.2) with CLICKABLE Pumpkins (`interact_pumpkin`)!"""
    grp = add_empty("landmark_pumpkin", (8.6, 0.0, 8.2), col)
    add_cyl("pump_curb", (0, 0.18, 0), 2.15, 0.36, m["stone_cream"], verts=20, col=col, parent=grp)
    add_cyl("pump_grass", (0, 0.37, 0), 1.92, 0.08, m["grass"], verts=20, col=col, parent=grp)

    pk = add_empty("interact_pumpkin", (0.0, 0.38, 0.0), col, grp)
    pump_prof = [(0.02, 0.0), (0.38, 0.04), (0.58, 0.22), (0.62, 0.44), (0.54, 0.68), (0.32, 0.84), (0.06, 0.88)]
    add_lathe("pump_1", (-0.52, 0.0, 0.36), pump_prof, m["pumpkin"], segs=18, col=col, parent=pk, rib_amp=0.10, rib_count=10, scale_xyz=(1.08, 0.92, 1.05))
    add_cyl("pump_1_stem", (-0.52, 0.86, 0.36), 0.09, 0.28, m["grass_dark"], verts=7, radius_top=0.05, col=col, parent=pk, rot_xyz=(0.2, 0, 0.25))
    add_lathe("pump_2", (0.28, 0.0, 0.62), pump_prof, m["pumpkin"], segs=16, col=col, parent=pk, rib_amp=0.10, rib_count=10, scale_xyz=(0.82, 0.72, 0.82))
    add_cyl("pump_2_stem", (0.28, 0.67, 0.62), 0.07, 0.22, m["grass_dark"], verts=7, radius_top=0.04, col=col, parent=pk, rot_xyz=(-0.15, 0, -0.2))
    add_leaf_cluster("pump_vines", (-0.15, 0.18, 0.18), 8, (0.68, 0.22, 0.45), 0.28, m["leaf1"], col, pk, seed=88)

    add_cyl("pump_sign_pole", (0.62, 1.1, -0.45), 0.08, 1.4, m["wood_warm"], verts=8, col=col, parent=grp)
    add_box("pump_sign_board", (0.62, 1.85, -0.45), (1.75, 0.72, 0.14), m["stripe_yellow"], col, grp, bevel=0.04)
    add_sign_plane("pump_sign_face", (0.62, 1.85, -0.37), 1.62, 0.62, m["sig_pumpkin"], col=col, parent=grp)

    for i in range(6):
        ang = i * (math.pi * 2.0 / 6.0) + 0.35
        sx, sz = math.cos(ang) * 2.75, math.sin(ang) * 2.75
        sg = add_empty(f"pump_stool_{i}", (sx, 0.0, sz), col, grp)
        add_cyl(f"ps_stem_{i}", (0, 0.24, 0), 0.22, 0.48, m["wood_warm"], verts=8, radius_top=0.18, col=col, parent=sg)
        add_sphere(f"ps_cap_{i}", (0, 0.48, 0), 0.44, m["wood_light"], segs=12, rings=7, scale=(1.05, 0.42, 1.0), col=col, parent=sg)


def build_midground_props(m, col):
    """Festive overhead bunting, 6 CLICKABLE streetlamps (`interact_streetlamp_0..5` with `lamp_bulb_0..5`), 2 benches (`interact_bench_0..1`), planters & Mailbox (`interact_mailbox`)."""
    flag_mats = [m["flag_r"], m["flag_y"], m["flag_b"], m["flag_p"], m["flag_g"]]

    pole_coords = [
        ("pole_fl", (-21.5, 0.0, 4.6), 8.2),
        ("pole_tl", (-17.45, 0.90, -1.22), 7.8),
        ("pole_tr", (6.05, 0.90, -1.22), 7.9),
        ("pole_sr", (22.05, 0.35, 2.60), 8.0),
    ]
    for pname, (px, py, pz), ph in pole_coords:
        pg = add_empty(pname, (px, py, pz), col)
        add_cyl(f"{pname}_b", (0, 0.25, 0), 0.22, 0.50, m["lamp_dark"], verts=8, radius_top=0.14, col=col, parent=pg)
        add_cyl(f"{pname}_p", (0, ph * 0.5, 0), 0.085, ph, m["lamp_dark"], verts=8, radius_top=0.055, col=col, parent=pg)
        add_sphere(f"{pname}_fin", (0, ph + 0.14, 0), 0.16, m["gold"], segs=8, rings=6, col=col, parent=pg)

    add_bunting_garland("bunting_left_diag", (-21.5, 8.15, 4.6), (6.05, 8.75, -1.22), sag=1.05, flag_count=22, cable_mat=m["lamp_dark"], flag_mats=flag_mats, flag_w=0.50, flag_h=0.60, col=col)
    add_bunting_garland("bunting_right_diag", (-17.45, 8.65, -1.22), (22.05, 8.30, 2.60), sag=1.15, flag_count=28, cable_mat=m["lamp_dark"], flag_mats=flag_mats, flag_w=0.50, flag_h=0.60, col=col)

    # 6 CLICKABLE Ornate Mole Streetlamps (`interact_streetlamp_0..5`) with named `lamp_bulb_0..5`!
    lamps = [
        ((-18.2, 0.0, 0.95), 3.60),
        ((7.30, 0.0, 1.35), 3.60),
        ((11.60, 0.0, 3.65), 3.45),
        ((22.50, 0.0, 3.65), 3.45),
        ((-3.95, 0.0, 8.20), 3.45),
        ((23.80, 0.35, -0.55), 3.30),
    ]
    for li, (lpos, lh) in enumerate(lamps):
        add_streetlamp(
            f"interact_streetlamp_{li}", lpos, m["lamp_dark"], m["lamp_glow"],
            height=lh, scale=1.0, col=col, accent_mat=m["gold"], bulb_name=f"lamp_bulb_{li}",
        )

    # 2 CLICKABLE Wooden Park Benches (`interact_bench_0`, `interact_bench_1`)
    add_park_bench("interact_bench_0", (-1.6, 0.0, 7.6), m["wood_light"], m["lamp_dark"], rot_y=0.25, col=col)
    add_park_bench("interact_bench_1", (4.8, 0.0, 2.2), m["wood_light"], m["lamp_dark"], rot_y=-0.58, col=col)

    # 6 Stone Flower Planters
    fl_mats = [m["pink_bow"], m["lamu_yellow"], m["flag_r"], m["sky_rail"], m["stucco_white"]]
    for pl_name, pl_pos, pl_r, pl_seed in (
        ("planter_1", (-17.0, 0.0, 1.05), 0.56, 201),
        ("planter_2", (5.70, 0.0, 1.05), 0.54, 202),
        ("planter_3", (12.30, 0.0, 4.35), 0.54, 203),
        ("planter_4", (22.10, 0.0, 4.35), 0.54, 204),
        ("planter_5", (-3.05, 0.0, 7.85), 0.52, 205),
        ("planter_6", (30.7, 0.28, 3.10), 0.52, 206),
    ):
        add_flower_planter(pl_name, pl_pos, m["stone_cream"], m["leaf1"], fl_mats, radius=pl_r, col=col, seed=pl_seed)

    # CLICKABLE Classic Red-and-Yellow Mole Mailbox (`interact_mailbox`) at (6.85, 0.90, -2.0)!
    mb = add_empty("interact_mailbox", (6.85, 0.90, -2.00), col, rot_y=-0.22)
    add_cyl("mb_base", (0, 0.14, 0), 0.36, 0.28, m["stripe_yellow"], verts=10, radius_top=0.26, col=col, parent=mb)
    add_cyl("mb_stand", (0, 0.54, 0), 0.18, 0.56, m["stripe_yellow"], verts=9, col=col, parent=mb)
    add_box("mb_body", (0, 1.12, 0), (0.62, 0.72, 0.54), m["red_bold"], col, mb, bevel=0.06)
    add_cyl("mb_dome", (0, 1.48, 0), 0.31, 0.54, m["red_bold"], verts=12, col=col, parent=mb, rot_xyz=(math.pi / 2.0, 0, 0))
    add_box("mb_band", (0, 0.88, 0), (0.66, 0.12, 0.58), m["stripe_yellow"], col, mb)
    add_box("mb_hood", (0, 1.38, 0.30), (0.46, 0.12, 0.16), m["gold"], col, mb, rot_xyz=(0.35, 0, 0))
    add_box("mb_slot", (0, 1.30, 0.28), (0.36, 0.06, 0.05), m["wood_dark"], col, mb)
    add_box("mb_env", (0, 1.08, 0.28), (0.32, 0.20, 0.04), m["stucco_white"], col, mb)
    add_box("mb_flag_arm", (0.34, 1.24, 0.04), (0.06, 0.36, 0.06), m["gold"], col, mb)
    add_box("mb_flag_tip", (0.34, 1.42, 0.12), (0.06, 0.14, 0.22), m["stripe_yellow"], col, mb)


def build_river_and_bridge(m, col):
    """Winding flowing stream (`anim_river_water`) & WALKABLE Arched Timber-Stone Bridge (`x in [24.2, 30.0], z in [-0.2, 2.8]`)!"""
    # Flowing S-curve stream passing cleanly directly under the walkable bridge at x = 27.1, z = 1.3!
    spine = [
        (26.8, 15.0), (26.9, 9.6), (27.0, 4.8), (27.1, 1.3),
        (27.2, -2.6), (27.6, -7.8), (28.4, -13.5), (29.4, -20.5), (30.6, -28.0),
    ]
    half_w = 2.65
    for layer_name, y_lvl, w_mul, mat_use, is_water in (
        ("mole_river_bed", -0.34, 1.12, m["river_bed"], False),
        ("anim_river_water", -0.18, 1.0, m["river_water"], True),
    ):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        rows = []
        cum_v = [0.0]
        for i in range(1, len(spine)):
            cum_v.append(cum_v[-1] + math.hypot(spine[i][0] - spine[i - 1][0], spine[i][1] - spine[i - 1][1]) * 0.25)
        for i, (sx, sz) in enumerate(spine):
            if i == 0:
                tx, tz = spine[1][0] - sx, spine[1][1] - sz
            elif i == len(spine) - 1:
                tx, tz = sx - spine[-2][0], sz - spine[-2][1]
            else:
                tx, tz = spine[i + 1][0] - spine[i - 1][0], spine[i + 1][1] - spine[i - 1][1]
            ln = max(1e-4, math.hypot(tx, tz))
            nx, nz = -tz / ln, tx / ln
            hw = half_w * w_mul
            v_l = bm.verts.new(t2b(sx - nx * hw, y_lvl, sz - nz * hw))
            v_r = bm.verts.new(t2b(sx + nx * hw, y_lvl, sz + nz * hw))
            rows.append((v_l, v_r))
        for i in range(len(rows) - 1):
            f = bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
            f.loops[0][uv_layer].uv = (0.0, cum_v[i])
            f.loops[1][uv_layer].uv = (1.0, cum_v[i])
            f.loops[2][uv_layer].uv = (1.0, cum_v[i + 1])
            f.loops[3][uv_layer].uv = (0.0, cum_v[i + 1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(layer_name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(layer_name, mesh)
        _apply_common(obj, layer_name, mat_use, col, smooth=False)
        if is_water:
            obj.visible_shadow = False

    # Riverbank boulders, reeds, lily pads & sparkling foam under the bridge!
    rng = random.Random(303)
    for i, (sx, sz) in enumerate(spine[:-1]):
        if -1.0 <= sz <= 3.6:
            continue  # Keep bridge entry banks clean & walkable!
        for side in (-1.0, 1.0):
            rx = sx + side * (half_w + 0.25 + rng.uniform(-0.15, 0.25))
            rz = sz + rng.uniform(-1.0, 1.0)
            add_sphere(f"riv_rock_{i}_{side:.0f}", (rx, -0.02, rz), rng.uniform(0.38, 0.62), m["stone_light"], segs=7, rings=5, scale=(1.2, 0.55, 0.95), col=col)
            if i % 2 == 0:
                add_leaf_cluster(f"riv_reed_{i}_{side:.0f}", (rx + side * 0.32, 0.25, rz + 0.45), 7, (0.38, 0.30, 0.38), 0.26, m["leaf1"], col=col, seed=310 + i * 3 + int(side + 2))

    # CLICKABLE sparkling water/lilypad target right beneath & beside bridge (`interact_bridge_water`)!
    bw = add_empty("interact_bridge_water", (27.1, -0.15, 1.3), col)
    for li, (lx, lz, lr, has_lotus) in enumerate(((0.0, 2.35, 0.42, True), (-0.75, 2.85, 0.32, False), (0.85, -1.95, 0.38, True), (-0.45, -2.45, 0.30, False))):
        add_cyl(f"riv_lily_{li}", (lx, 0.0, lz), lr, 0.03, m["leaf1"], verts=10, col=col, parent=bw)
        if has_lotus:
            add_sphere(f"riv_lotus_{li}", (lx, 0.08, lz), 0.14, m["pink_bow"], segs=8, rings=6, scale=(1.0, 0.65, 1.0), col=col, parent=bw)
    # Sparkling foam rings around river stones beneath bridge
    for fi, (fx, fz) in enumerate(((-1.35, 0.55), (1.20, 2.05), (0.15, 0.0))):
        add_sphere(f"riv_stone_b_{fi}", (fx, -0.12, fz), 0.34, m["stone_mid"], segs=7, rings=5, scale=(1.2, 0.55, 0.9), col=col, parent=bw)
        ft = add_torus(f"riv_foam_{fi}", (fx, -0.02, fz), 0.44, 0.05, m["water_ripple"], major_seg=16, minor_seg=5, col=col, parent=bw)
        ft.scale = (1.0, 1.0, 0.18)
        ft.visible_shadow = False

    # === WALKABLE ARCHED TIMBER-AND-STONE FOOTBRIDGE (x in [24.2, 30.0], z in [-0.2, 2.8]) ===
    # Exact height formula matching scene_layout.json & Three.js getGroundHeight:
    # u = (x - 24.2) / 5.8 -> y(u) = 0.35*(1-u) + 0.25*u + 0.75*sin(pi*u)
    def bridge_y(u):
        return 0.35 * (1.0 - u) + 0.25 * u + 0.75 * math.sin(math.pi * u)

    br = add_empty("mole_river_bridge", (0.0, 0.0, 0.0), col)
    bx0, bx1 = 24.2, 30.0
    span = bx1 - bx0
    bz_c = 1.30
    bw_z = 3.00
    n_planks = 16

    # Arched cream-stone side structural girders
    for side, bz in (("F", bz_c + bw_z * 0.48), ("B", bz_c - bw_z * 0.48)):
        bm_a = bmesh.new()
        segs_a = 14
        top_v, bot_v = [], []
        for i in range(segs_a + 1):
            u = i / float(segs_a)
            bx = bx0 + u * span
            by_top = bridge_y(u) - 0.02
            by_bot = max(-0.42, bridge_y(u) - 0.46)
            top_v.append(bm_a.verts.new(t2b(bx, by_top, bz)))
            bot_v.append(bm_a.verts.new(t2b(bx, by_bot, bz)))
        for i in range(segs_a):
            bm_a.faces.new((bot_v[i], bot_v[i + 1], top_v[i + 1], top_v[i]))
        bmesh.ops.solidify(bm_a, geom=list(bm_a.faces), thickness=0.24)
        bmesh.ops.recalc_face_normals(bm_a, faces=bm_a.faces)
        ma = bpy.data.meshes.new(f"bridge_arch_{side}")
        bm_a.to_mesh(ma)
        bm_a.free()
        _apply_common(bpy.data.objects.new(f"bridge_arch_{side}", ma), f"bridge_arch_{side}", m["stone_cream"], col, br, smooth=False)

    # Curved timber plank treads following bridge_y(u) cleanly!
    for pi in range(n_planks):
        u = (pi + 0.5) / float(n_planks)
        bx = bx0 + u * span
        by = bridge_y(u) - 0.06
        dy_dx = (-0.10 + 0.75 * math.pi * math.cos(math.pi * u)) / span
        slope = math.atan(dy_dx)
        add_box(f"br_plank_{pi}", (bx, by, bz_c), (span / n_planks - 0.03, 0.12, bw_z), m["wood_light"] if pi % 2 == 0 else m["wood_warm"], col, br, rot_xyz=(0, 0, slope), bevel=0.015)

    # Carved wooden bridge posts, curved handrails & warm glowing bridge lanterns (`lamp_bulb_bridge_*`)!
    b_lamp_idx = 0
    for side, bz in (("F", bz_c + bw_z * 0.46), ("B", bz_c - bw_z * 0.46)):
        pts = []
        for k in range(5):
            u = k / 4.0
            bx = bx0 + 0.12 + u * (span - 0.24)
            by = bridge_y(u)
            pts.append((bx, by))
            add_box(f"br_post_{side}_{k}", (bx, by + 0.48, bz), (0.18, 0.98, 0.18), m["wood_dark"], col, br, bevel=0.02)
            if k == 2:
                add_sphere(f"lamp_bulb_bridge_{b_lamp_idx}", (bx, by + 1.08, bz), 0.16, m["lamp_glow"], segs=9, rings=6, col=col, parent=br)
                add_cyl(f"br_lhat_{side}_{k}", (bx, by + 1.24, bz), 0.18, 0.12, m["lamp_dark"], verts=8, radius_top=0.03, col=col, parent=br)
                b_lamp_idx += 1
            elif k in (0, 4):
                add_sphere(f"br_fin_{side}_{k}", (bx, by + 1.04, bz), 0.12, m["gold"], segs=8, rings=6, col=col, parent=br)
        for k in range(4):
            x0_r, y0_r = pts[k]
            x1_r, y1_r = pts[k + 1]
            mx, my = (x0_r + x1_r) * 0.5, (y0_r + y1_r) * 0.5 + 0.86
            sl = math.hypot(x1_r - x0_r, y1_r - y0_r)
            ang = math.atan2(y1_r - y0_r, x1_r - x0_r)
            add_box(f"br_rail_{side}_{k}", (mx, my, bz), (sl + 0.06, 0.11, 0.14), m["wood_warm"], col, br, rot_xyz=(0, 0, ang), bevel=0.02)
            add_box(f"br_mrail_{side}_{k}", (mx, my - 0.36, bz), (sl + 0.04, 0.07, 0.08), m["wood_light"], col, br, rot_xyz=(0, 0, ang))


def build_framing_and_backdrop(m, col):
    """Foreground framing trees, signposts, 3-layer rolling foothills & snow-capped Mole Mountains, distant Mole Castle & clouds."""
    # Framing cartoon trees (generous clearance from Police Station west wall x=-24.8 & window z=-11.5!)
    add_tree("left_hero_tree", (-28.6, 0.0, 2.2), m["trunk"], m["leaf1"], m["leaf2"], scale=1.55, col=col, flower_mat=m["pink_bow"])
    add_tree("fg_tree_left", (-27.0, 0.0, 8.6), m["trunk"], m["leaf2"], m["leaf1"], scale=1.42, col=col, flower_mat=m["lamu_yellow"])
    add_tree("fg_tree_right", (30.2, 0.22, 10.6), m["trunk"], m["leaf1"], m["leaf2"], scale=1.28, col=col, flower_mat=m["pink_bow"])
    add_tree("bg_tree_left", (-30.8, 0.9, -15.6), m["trunk"], m["leaf2"], m["leaf1"], scale=1.35, col=col, flower_mat=m["pink_bow"])
    add_tree("east_bank_tree", (32.0, 0.22, -2.8), m["trunk"], m["leaf1"], m["leaf2"], scale=1.38, col=col, flower_mat=m["lamu_yellow"])
    add_tree("east_bank_tree2", (32.8, 0.22, 5.8), m["trunk"], m["leaf2"], m["leaf1"], scale=1.30, col=col, flower_mat=m["pink_bow"])

    # Low flowering bushes & curb stones framing front plaza edges
    for i, (bx, bz) in enumerate([(-22.5, 11.2), (-20.5, 11.8), (20.4, 11.6), (22.4, 10.8)]):
        add_leaf_cluster(f"fg_bush_{i}", (bx, 0.48, bz), 12, (0.82, 0.44, 0.64), 0.32, m["leaf1"] if i % 2 == 0 else m["leaf2"], col=col, seed=400 + i)
        add_sphere(f"fg_bfl_{i}", (bx + 0.18, 0.80, bz + 0.15), 0.13, m["pink_bow"] if i % 2 == 0 else m["lamu_yellow"], segs=7, rings=5, col=col)

    # Classic directional wooden signposts (阳光牧场 & 摩尔城堡 right at East Bridge landing!)
    sg_l = add_empty("signpost_farm", (-22.2, 0.90, -1.8), col, rot_y=0.18)
    add_cyl("sg_l_pole", (0, 0.85, 0), 0.10, 1.7, m["wood_warm"], verts=8, col=col, parent=sg_l)
    add_box("sg_l_board", (0, 1.48, 0.08), (1.75, 0.62, 0.12), m["wood_light"], col, sg_l, bevel=0.03)
    add_sign_plane("sg_l_face", (0, 1.48, 0.15), 1.66, 0.56, m["sig_farm"], col=col, parent=sg_l)

    sg_r = add_empty("signpost_castle", (30.5, 0.28, -0.55), col, rot_y=-0.32)
    add_cyl("sg_r_pole", (0, 0.85, 0), 0.10, 1.7, m["wood_warm"], verts=8, col=col, parent=sg_r)
    add_box("sg_r_board", (0, 1.48, 0.08), (1.75, 0.62, 0.12), m["wood_light"], col, sg_r, bevel=0.03)
    add_sign_plane("sg_r_face", (0, 1.48, 0.15), 1.66, 0.56, m["sig_castle"], col=col, parent=sg_r)

    # LAYER 1: Rolling green foothills & pines behind buildings (pushed cleanly back to z <= -28 so rear windows NEVER clip hills!)
    for i, (hx, hy, hz, rx, ry, rz, mat_k) in enumerate([
        (-32.0, -2.0, -28.5, 16.0, 6.8, 8.0, "grass_hill"),
        (-14.5, -2.4, -29.5, 15.5, 6.2, 7.5, "grass"),
        (2.0, -2.2, -30.5, 16.0, 6.6, 8.0, "grass_hill"),
        (19.0, -2.4, -29.5, 15.0, 6.0, 7.5, "grass"),
        (37.0, -1.6, -28.0, 16.5, 7.2, 8.8, "grass_hill"),
    ]):
        add_sphere(f"bg_foothill_{i}", (hx, hy, hz), 1.0, m[mat_k], segs=12, rings=8, scale=(rx, ry, rz), col=col)

    forest_pines = [
        (-28.0, 0.6, -23.5, 1.45), (-21.5, 0.8, -24.2, 1.38), (-14.8, 0.9, -24.8, 1.30),
        (-7.5, 1.0, -24.6, 1.40), (-0.5, 1.0, -24.2, 1.32), (6.5, 0.9, -24.0, 1.42),
        (13.5, 0.8, -24.8, 1.30), (20.8, 0.8, -24.5, 1.42), (33.5, 0.6, -16.5, 1.48),
        (35.8, 0.3, -7.5, 1.40),
    ]
    for pi, (px, py, pz, ps) in enumerate(forest_pines):
        add_pine_tree(f"bg_pine_{pi}", (px, py, pz), m["trunk"], m["grass_pine"] if pi % 2 == 0 else m["grass_dark"], scale=ps, col=col)

    # LAYER 2: Mid-distance alpine ridge + twin majestic snow-capped 摩尔拉雅雪山 peaks
    for i, (mx, my, mz, rx, ry, rz) in enumerate([
        (-29.0, -2.5, -40.5, 20.0, 10.5, 9.5),
        (-4.5, -2.5, -41.0, 19.0, 9.6, 9.0),
        (21.0, -2.5, -41.5, 20.5, 10.0, 9.5),
    ]):
        add_sphere(f"bg_mid_ridge_{i}", (mx, my, mz), 1.0, m["mountain_mid"], segs=10, rings=7, scale=(rx, ry, rz), col=col)

    add_alpine_peak("moya_peak_main", (-1.5, -0.5, -50.0), base_r=16.5, height=23.0, rock_mat=m["mountain_rock"], snow_mat=m["mountain_snow"], col=col, seed=71, snow_ratio=0.58)
    add_alpine_peak("moya_peak_east", (15.5, -0.5, -51.5), base_r=14.0, height=19.5, rock_mat=m["mountain_rock"], snow_mat=m["mountain_snow"], col=col, seed=72, snow_ratio=0.60)
    add_alpine_peak("moya_peak_west", (-19.0, -0.5, -48.5), base_r=14.0, height=18.0, rock_mat=m["mountain_rock"], snow_mat=m["mountain_snow"], col=col, seed=73, snow_ratio=0.64)

    # Distant Mole Castle (摩尔城堡) across the river & arched bridge!
    cs = add_empty("bg_castle", (34.5, 1.0, -26.0), col, rot_y=-0.36)
    add_box("cs_wall", (0.0, 2.2, 0.0), (8.4, 4.4, 3.6), m["castle_gold"], col, cs, bevel=0.08)
    add_box("cs_keep", (0.0, 5.2, -0.8), (4.4, 4.8, 3.0), m["castle_gold"], col, cs, bevel=0.08)
    add_arch_door("cs_gate", (0.0, 0.0, 1.82), 2.0, 2.7, m["stone_cream"], m["wood_dark"], m["gold"], col, cs)
    for ti, (sx, th, tr, sz, sp_mat) in enumerate((
        (-4.0, 6.6, 0.92, 0.6, m["stripe_yellow"]),
        (-2.1, 8.4, 0.96, -0.4, m["roof_blue_l"]),
        (0.0, 11.2, 1.22, -0.8, m["stripe_yellow"]),
        (2.1, 8.2, 0.96, -0.4, m["roof_blue_l"]),
        (4.0, 6.4, 0.92, 0.6, m["stripe_yellow"]),
    )):
        add_cyl(f"cs_tw_{ti}", (sx, th * 0.5, sz), tr, th, m["castle_gold"], verts=9, col=col, parent=cs)
        add_cyl(f"cs_sp_{ti}", (sx, th + 1.55, sz), tr * 1.26, 3.1, sp_mat, verts=9, radius_top=0.04, col=col, parent=cs)

    # LAYER 3: Multi-depth fluffy clouds (EXACT NAMES anim_cloud_*, visible_shadow=False!)
    for i, (cx, cy, cz, sc) in enumerate((
        (-24.5, 15.8, -24.0, 1.35),
        (-7.0, 19.0, -34.0, 1.30),
        (12.5, 16.4, -27.0, 1.40),
        (30.5, 15.2, -23.5, 1.20),
        (-18.5, 20.6, -42.5, 1.60),
        (20.0, 20.2, -44.0, 1.55),
    )):
        cg = add_empty(f"anim_cloud_{i}", (cx, cy, cz), col)
        for tag, off, r, scl in (
            ("a", (0, 0, 0), 1.6 * sc, (1.35, 0.72, 0.75)),
            ("b", (-1.35 * sc, -0.25 * sc, 0), 1.15 * sc, (1.2, 0.70, 0.72)),
            ("c", (1.4 * sc, -0.2 * sc, 0), 1.2 * sc, (1.2, 0.70, 0.72)),
        ):
            cl_s = add_sphere(f"cl_{i}_{tag}", off, r, m["cloud"], segs=9, rings=6, scale=scl, col=col, parent=cg)
            cl_s.visible_shadow = False


def set_cutaways_hidden(hidden=True):
    for cname in ("cutaway_police", "cutaway_press", "cutaway_guide", "cutaway_church"):
        obj = bpy.data.objects.get(cname)
        if obj is None:
            continue
        def _recurse(o):
            o.hide_render = hidden
            o.hide_viewport = hidden
            for ch in o.children:
                _recurse(ch)
        _recurse(obj)


def main():
    clear_scene()
    col = get_or_create_collection("Plaza")
    m = make_materials()
    build_ground_and_terrace(m, col)
    build_police_station(m, col)
    build_newspaper_office(m, col)
    build_guide_house(m, col)
    build_mole_bank(m, col)
    build_rescue_clinic(m, col)
    build_heart_church(m, col)
    build_wishing_pool(m, col)
    build_pumpkin_stand(m, col)
    build_midground_props(m, col)
    build_river_and_bridge(m, col)
    build_framing_and_backdrop(m, col)

    # Compact static geometry while strictly preserving anim_*, cutaway_*, interact_*, glass_*, lamp_bulb_*!
    merge_static_by_material(col)

    # Warm outdoor sun + sky + gentle interior point fill lights for Cycles beauty verification
    setup_world_sky((0.46, 0.78, 0.98), strength=0.95)
    add_sun("KeySun", energy=3.2, color=(1.0, 0.96, 0.88), rot_deg=(46, 8, -28))
    add_area_light("SkyFill", (0, 22, 18), (0, 1, -2), energy=260.0, color=(0.82, 0.92, 1.0), size=22.0)
    # Soft warm indoor fill lights (exported GLB excludes lights, purely for Cycles verification!)
    add_area_light("IntLightChurch", (17.2, 4.9, -12.2), (17.2, 0.5, -13.0), energy=280.0, color=(1.0, 0.92, 0.76), size=6.0)
    add_area_light("IntLightPolice", (-20.7, 4.6, -11.5), (-20.7, 1.0, -12.0), energy=180.0, color=(1.0, 0.94, 0.82), size=4.5)
    add_area_light("IntLightPress", (-12.2, 6.6, -13.2), (-12.2, 3.3, -13.5), energy=180.0, color=(1.0, 0.94, 0.84), size=4.5)
    add_area_light("IntLightGuide", (-4.0, 4.2, -11.9), (-4.0, 1.0, -12.5), energy=180.0, color=(1.0, 0.95, 0.86), size=4.5)

    # Export clean GLB BEFORE hiding cutaways or opening doors for diagnostic renders!
    set_cutaways_hidden(False)
    save_blend("love_church_plaza.blend")
    export_glb("plaza.glb")

    if os.environ.get("SKIP_RENDERS") == "1":
        return

    setup_cycles_render(960, 560, samples=24)

    # 1. Full unified plaza beauty view (including arched bridge & flowing river on the right!)
    add_camera("CamBeautyV4", (1.2, 15.2, 38.0), (1.0, 2.2, -4.0), lens=25.0)
    render_to("plaza_v4_beauty.png")

    # 2. Closeup of Heart Church, swinging doors, transparent stained glass & walkable Arched Bridge (小桥流水!)
    add_camera("CamBridgeChurch", (19.5, 6.8, 12.6), (22.5, 1.8, -2.0), lens=24.0)
    render_to("plaza_v4_bridge_church.png")

    # 3. Elevated 3/4 Cutaway view (hide cutaway_* roofs & swing doors open 75 deg to showcase ALL 4 furnished interiors!)
    set_cutaways_hidden(True)
    for dname, ang in (
        ("anim_door_police", 1.3),
        ("anim_door_press", 1.3),
        ("anim_door_guide_L", 1.3),
        ("anim_door_guide_R", -1.3),
        ("anim_door_church_L", 1.3),
        ("anim_door_church_R", -1.3),
    ):
        d = bpy.data.objects.get(dname)
        if d:
            d.rotation_euler = Euler((0.0, 0.0, ang), "XYZ")
    add_camera("CamCutaway", (-0.8, 28.0, 15.0), (-0.8, 1.2, -12.5), lens=23.0)
    render_to("plaza_v4_cutaway_interiors.png")

    # 4. Inside Heart Church looking RIGHT OUT through open double doors & translucent stained-glass windows onto the sunny Plaza & Bridge!
    set_cutaways_hidden(False)
    add_camera("CamInsideLookingOut", (16.8, 2.25, -13.0), (17.8, 1.65, 2.5), lens=22.0)
    render_to("plaza_v4_inside_looking_out.png")


if __name__ == "__main__":
    main()
