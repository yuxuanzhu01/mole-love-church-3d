#!/usr/bin/env python3
"""
Generate Next-Gen Stylized Miniature PBR Texture Sets (BaseColor + Normal + Roughness)
for Plaza Cobblestones, Ceramic Roof Shingles, Dressed Stone Walls, Architectural Stucco,
and fixed 2D Mole Portraits.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/antigravity/mole_love_church"
TEX_DIR = os.path.join(ROOT, "blender/textures")
AVATAR_PATH = os.path.join(ROOT, "dist/assets/ui/mole_head_avatar.png")


def tileable_fbm(size, octaves=(4, 8, 16, 32, 64), seed=42):
    """Fast seamless periodic fBm noise in [0, 1]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 0.5
    tot = 0.0
    for freq in octaves:
        grid = rng.random((freq, freq), dtype=np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize(
            (size, size), resample=Image.Resampling.BICUBIC
        )
        acc += (np.asarray(im, dtype=np.float32) / 255.0) * amp
        tot += amp
        amp *= 0.52
    acc /= max(tot, 1e-6)
    return np.clip(acc, 0.0, 1.0)


def height_to_normal(h, strength=4.2):
    """Convert seamless 2D heightfield [0..1] to OpenGL tangent-space normal map (uint8 RGB)."""
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    nx = -dx
    ny = dy  # OpenGL +Y up
    nz = np.ones_like(h)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([
        (nx * inv_len * 0.5 + 0.5) * 255.0,
        (ny * inv_len * 0.5 + 0.5) * 255.0,
        (nz * inv_len * 0.5 + 0.5) * 255.0,
    ], axis=-1)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def save_rgb(arr, name, quantize=None):
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    if quantize:
        im = im.quantize(colors=quantize, method=Image.Quantize.MEDIANCUT).convert("RGB")
    im.save(os.path.join(TEX_DIR, name), optimize=True)


def save_gray(arr, name):
    im = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="L")
    im.save(os.path.join(TEX_DIR, name), optimize=True)


def build_cobble_pbr(size=512):
    """Warm miniature sandstone cobblestone plaza with chamfered edges, mortar dust AO, grain & normal/roughness."""
    rows, cols = 8, 6
    rng = np.random.default_rng(108)
    fbm_macro = tileable_fbm(size, (4, 8, 16, 32), seed=11)
    fbm_micro = tileable_fbm(size, (16, 32, 64, 128), seed=23)

    h = np.zeros((size, size), dtype=np.float32)
    ao = np.zeros((size, size), dtype=np.float32)
    edge_wear = np.zeros((size, size), dtype=np.float32)
    base = np.zeros((size, size, 3), dtype=np.float32)

    # Warm sandy mortar background
    mortar_col = np.array([112.0, 98.0, 82.0], dtype=np.float32)
    base[:] = mortar_col * (0.86 + 0.24 * fbm_micro[:, :, None])
    h[:] = 0.08 + 0.06 * fbm_micro
    ao[:] = 0.35

    yy, xx = np.mgrid[0:size, 0:size]
    cell_h = size / rows
    cell_w = size / cols

    palette = [
        (216, 198, 168),
        (205, 184, 152),
        (224, 208, 180),
        (194, 174, 146),
        (212, 188, 158),
    ]

    for r in range(rows):
        shift = (r % 2) * 0.5 * cell_w
        for c in range(cols):
            cx = (c * cell_w + shift + cell_w * 0.5) % size
            cy = (r + 0.5) * cell_h
            # Wrapped signed distance to cell center
            dx = np.abs(xx - cx)
            dx = np.minimum(dx, size - dx)
            dy = np.abs(yy - cy)
            dy = np.minimum(dy, size - dy)

            hw = cell_w * 0.435
            hh = cell_h * 0.42
            # Rounded rectangle SDF
            qx = np.maximum(dx - (hw - 8.0), 0.0)
            qy = np.maximum(dy - (hh - 8.0), 0.0)
            dist_edge = np.sqrt(qx * qx + qy * qy) - 8.0
            inside = dist_edge < 0.0
            if not np.any(inside):
                continue

            # Smooth miniature chamfered bevel profile
            depth = np.clip(-dist_edge / 11.0, 0.0, 1.0)
            bevel_h = np.sqrt(depth) * 0.72 + 0.22
            # Subtle crown dome on each stone
            dome = np.clip(1.0 - (dx / (hw + 1e-5)) ** 2 * 0.16 - (dy / (hh + 1e-5)) ** 2 * 0.16, 0.78, 1.0)
            stone_h = bevel_h * dome + (fbm_micro - 0.5) * 0.08 + (fbm_macro - 0.5) * 0.06
            stone_h = np.clip(stone_h, 0.15, 1.0)

            h = np.where(inside, stone_h, h)
            ao = np.where(inside, np.clip(0.55 + depth * 0.45, 0.45, 1.0), ao)
            wear = np.clip(np.exp(-((depth - 0.30) ** 2) / 0.035), 0.0, 1.0)
            edge_wear = np.where(inside, wear, edge_wear)

            col = np.array(palette[rng.integers(0, len(palette))], dtype=np.float32)
            col *= rng.uniform(0.94, 1.06)
            for ch in range(3):
                base[:, :, ch] = np.where(inside, col[ch], base[:, :, ch])

    # Apply mineral grain, AO darkening in crevices, and worn warm edge highlights
    grain_mod = 0.88 + 0.22 * fbm_micro + (fbm_macro - 0.5) * 0.10
    base = base * grain_mod[:, :, None] * ao[:, :, None]
    base += edge_wear[:, :, None] * np.array([22.0, 19.0, 14.0])

    # Roughness: dusty mortar is matte (0.94), stone body 0.66..0.82, worn stone edges 0.52
    rough = np.where(h < 0.16, 0.94, 0.68 + 0.16 * (1.0 - fbm_micro) - 0.15 * edge_wear)
    rough = np.clip(rough, 0.46, 0.96)

    save_rgb(base, "cobble_plaza.png")
    save_rgb(height_to_normal(h, strength=5.0), "cobble_plaza_normal.png")
    save_gray(rough, "cobble_plaza_rough.png")
    print("Generated Cobblestone PBR set (512x512)")


def build_roof_shingles_pbr(prefix, base_rgb, hi_rgb, dark_rgb, size=512):
    """Sculpted overlapping rounded ceramic/slate roof shingles with 3D curvature, overlap AO & PBR maps."""
    rows, cols = 8, 8
    rng = np.random.default_rng(abs(hash(prefix)) % 10000)
    fbm_micro = tileable_fbm(size, (16, 32, 64, 128), seed=31)
    fbm_macro = tileable_fbm(size, (4, 8, 16), seed=41)

    cell_h = size / rows
    cell_w = size / cols
    yy, xx = np.mgrid[0:size, 0:size]

    h = np.zeros((size, size), dtype=np.float32)
    ao = np.ones((size, size), dtype=np.float32)
    col_map = np.zeros((size, size, 3), dtype=np.float32)

    base_arr = np.array(base_rgb, dtype=np.float32)
    hi_arr = np.array(hi_rgb, dtype=np.float32)
    dark_arr = np.array(dark_rgb, dtype=np.float32)
    col_map[:] = dark_arr

    # Paint rows from top to bottom so lower courses overlap naturally, wrapping vertically
    for r in range(-1, rows + 1):
        shift = (r % 2) * 0.5 * cell_w
        y0 = r * cell_h
        for c in range(-1, cols + 2):
            x0 = c * cell_w + shift
            # Local normalized coords inside each shingle
            u = (xx - x0) / cell_w
            v = (yy - y0) / cell_h
            # Rounded bottom arch mask (u in [0.04, 0.96], v in [0.0, 1.18] with semicircular bottom tip)
            cu = (u - 0.5) * 2.0
            arch_bot = 0.72 + 0.42 * np.sqrt(np.clip(1.0 - cu * cu, 0.0, 1.0))
            mask = (u >= 0.03) & (u <= 0.97) & (v >= 0.0) & (v <= arch_bot)
            if not np.any(mask):
                continue

            # Shingle 3D thickness profile: ramps up toward bottom overlapping edge + gentle cylindrical arch
            cyl_arch = np.sqrt(np.clip(1.0 - (cu * 0.85) ** 2, 0.15, 1.0))
            lip_dist = np.clip((arch_bot - v) / 0.18, 0.0, 1.0)
            tile_h = (0.30 + 0.50 * np.clip(v / 1.1, 0.0, 1.0)) * (0.78 + 0.22 * cyl_arch) * (0.85 + 0.15 * np.sqrt(lip_dist))

            # Subtle per-tile tonal variation
            tint = rng.uniform(0.91, 1.08)
            tile_col = (base_arr * (0.82 + 0.26 * cyl_arch[:, :, None]) + hi_arr * (0.14 * (1.0 - lip_dist[:, :, None]))) * tint
            # Cast AO shadow just under the top edge where upper course overlaps
            top_ao = np.clip(0.58 + 0.42 * (v / 0.34), 0.58, 1.0)
            side_ao = np.clip(1.0 - 0.25 * (cu ** 4), 0.75, 1.0)

            h = np.where(mask, tile_h, h)
            ao = np.where(mask, top_ao * side_ao, ao)
            for ch in range(3):
                col_map[:, :, ch] = np.where(mask, tile_col[:, :, ch], col_map[:, :, ch])

    h = np.clip(h + (fbm_micro - 0.5) * 0.045, 0.0, 1.0)
    col_map = col_map * ao[:, :, None] * (0.90 + 0.18 * fbm_micro[:, :, None]) * (0.94 + 0.12 * fbm_macro[:, :, None])

    # Ceramic/slate glaze roughness: subtle sheen on tile crests (0.42..0.64), matte in overlap crevices (0.85)
    rough = np.clip(0.46 + (1.0 - ao) * 0.40 + (fbm_micro - 0.5) * 0.14, 0.38, 0.88)

    save_rgb(col_map, f"{prefix}.png")
    save_rgb(height_to_normal(h, strength=5.5), f"{prefix}_normal.png")
    save_gray(rough, f"{prefix}_rough.png")
    print(f"Generated Roof Shingles PBR set: {prefix}")


def build_wall_stone_pbr(size=512):
    """Dressed chiseled stone masonry blocks with mortar joints, micro-grain, AO & normal/roughness."""
    rows, cols = 8, 4
    rng = np.random.default_rng(77)
    fbm_macro = tileable_fbm(size, (4, 8, 16, 32), seed=51)
    fbm_micro = tileable_fbm(size, (16, 32, 64, 128), seed=61)

    cell_h = size / rows
    cell_w = size / cols
    yy, xx = np.mgrid[0:size, 0:size]

    h = np.full((size, size), 0.10, dtype=np.float32)
    ao = np.full((size, size), 0.42, dtype=np.float32)
    base = np.zeros((size, size, 3), dtype=np.float32)
    base[:] = np.array([76.0, 84.0, 94.0]) * (0.88 + 0.22 * fbm_micro[:, :, None])

    pal = [
        (132, 146, 162),
        (118, 132, 148),
        (144, 156, 170),
        (124, 136, 150),
    ]

    for r in range(rows):
        shift = (r % 2) * 0.5 * cell_w
        for c in range(cols):
            cx = (c * cell_w + shift + cell_w * 0.5) % size
            cy = (r + 0.5) * cell_h
            dx = np.minimum(np.abs(xx - cx), size - np.abs(xx - cx))
            dy = np.minimum(np.abs(yy - cy), size - np.abs(yy - cy))
            hw, hh = cell_w * 0.455, cell_h * 0.425
            qx = np.maximum(dx - (hw - 5.0), 0.0)
            qy = np.maximum(dy - (hh - 5.0), 0.0)
            d_edge = np.sqrt(qx * qx + qy * qy) - 5.0
            inside = d_edge < 0.0
            if not np.any(inside):
                continue
            depth = np.clip(-d_edge / 9.0, 0.0, 1.0)
            stone_h = 0.24 + 0.66 * np.sqrt(depth) + (fbm_micro - 0.5) * 0.11 + (fbm_macro - 0.5) * 0.08
            h = np.where(inside, np.clip(stone_h, 0.18, 1.0), h)
            ao = np.where(inside, np.clip(0.60 + 0.40 * depth, 0.50, 1.0), ao)
            col = np.array(pal[rng.integers(0, len(pal))], dtype=np.float32) * rng.uniform(0.93, 1.07)
            for ch in range(3):
                base[:, :, ch] = np.where(inside, col[ch], base[:, :, ch])

    base = base * ao[:, :, None] * (0.87 + 0.24 * fbm_micro[:, :, None])
    rough = np.where(h < 0.16, 0.94, np.clip(0.70 + 0.18 * (1.0 - fbm_micro), 0.56, 0.92))

    save_rgb(base, "wall_stone_blocks.png")
    save_rgb(height_to_normal(h, strength=5.2), "wall_stone_blocks_normal.png")
    save_gray(rough, "wall_stone_blocks_rough.png")
    print("Generated Wall Stone Blocks PBR set (512x512)")


def build_stucco_plaster_pbr(size=256):
    """Subtle hand-troweled miniature plaster normal + roughness maps for church/plaza stucco walls."""
    fbm_macro = tileable_fbm(size, (4, 8, 16), seed=81)
    fbm_micro = tileable_fbm(size, (16, 32, 64, 128), seed=91)
    h = np.clip(0.55 * fbm_macro + 0.45 * fbm_micro, 0.0, 1.0)
    rough = np.clip(0.66 + (fbm_macro - 0.5) * 0.18 + (fbm_micro - 0.5) * 0.10, 0.54, 0.86)
    save_rgb(height_to_normal(h, strength=2.2), "stucco_plaster_normal.png")
    save_gray(rough, "stucco_plaster_rough.png")
    print("Generated Stucco Plaster PBR maps (256x256)")


def fix_police_portrait():
    """Replace crude geometric 2D Mole portrait with classic round Mole avatar in framed officer painting."""
    w, h = 256, 320
    img = Image.new("RGB", (w, h), (96, 52, 26))
    d = ImageDraw.Draw(img)
    # Ornate wooden + gold inner frame
    d.rectangle([10, 10, w - 10, h - 10], outline=(196, 152, 74), width=5)
    d.rectangle([20, 20, w - 20, h - 20], fill=(232, 218, 192), outline=(140, 102, 48), width=3)

    # Soft painterly backdrop vignette
    bg = Image.new("RGBA", (w - 46, h - 46), (222, 208, 182, 255))
    bd = ImageDraw.Draw(bg)
    bd.ellipse([18, 22, w - 64, h - 80], fill=(244, 234, 212, 255))
    bg = bg.filter(ImageFilter.GaussianBlur(10))
    img.paste(bg.convert("RGB"), (23, 23))
    d = ImageDraw.Draw(img)

    # Officer uniform shoulders & sash
    d.ellipse([48, 212, w - 48, h + 20], fill=(38, 52, 78), outline=(22, 30, 48), width=3)
    d.line([(86, 224), (168, 294)], fill=(244, 238, 224), width=12)
    d.ellipse([116, 242, 138, 264], fill=(238, 196, 68), outline=(168, 124, 30), width=2)

    # Authentic round Mole avatar head!
    if os.path.exists(AVATAR_PATH):
        av = Image.open(AVATAR_PATH).convert("RGBA").resize((132, 132), Image.Resampling.LANCZOS)
        mask = Image.new("L", (132, 132), 0)
        ImageDraw.Draw(mask).ellipse([2, 2, 130, 130], fill=255)
        img.paste(av, ((w - 132) // 2, 92), mask)

    # Classic navy officer peaked cap sitting cleanly on top of the round head
    d = ImageDraw.Draw(img)
    d.polygon([(70, 102), (186, 102), (176, 60), (80, 60)], fill=(36, 52, 84), outline=(20, 30, 52))
    d.rectangle([66, 98, 190, 112], fill=(24, 34, 56))
    d.rectangle([76, 92, 180, 99], fill=(238, 196, 68))
    d.ellipse([116, 68, 140, 90], fill=(244, 206, 76), outline=(162, 120, 32), width=2)

    img.save(os.path.join(TEX_DIR, "sign_police_portrait.png"), optimize=True)
    print("Upgraded 2D Police Mole portrait with authentic round Mole avatar")


if __name__ == "__main__":
    build_cobble_pbr(512)
    build_roof_shingles_pbr("roof_shingles_blue", (56, 124, 202), (102, 168, 238), (34, 78, 138), 512)
    build_roof_shingles_pbr("roof_shingles_green", (54, 156, 76), (106, 204, 114), (30, 96, 44), 512)
    build_roof_shingles_pbr("roof_shingles_red", (196, 68, 54), (236, 112, 88), (124, 36, 28), 512)
    build_wall_stone_pbr(512)
    build_stucco_plaster_pbr(256)
    fix_police_portrait()
