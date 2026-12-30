#!/usr/bin/env python3
"""Generate crisp, cartoon-styled 2D signage and surface textures for Blender 3D scenes.

All textures match the classic Mole's World 2D maps from museum.61player.com/map.html
(2-5.webp, 18.webp, 44-1.webp, 45-1.webp, 46-1.webp) and are quantized to small PNGs
so exported GLBs fit comfortably inside Xiaohongshu's 10 MiB ZIP budget.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/home/antigravity/mole_love_church/blender/textures"
FONT_CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def get_font(size):
    try:
        return ImageFont.truetype(FONT_CJK, size)
    except Exception:
        return ImageFont.load_default()


def save_png(img, name, colors=96):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    if img.mode == "RGBA":
        # Quantize keeping alpha via FASTOCTREE
        q = img.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        q.save(path, "PNG", optimize=True)
    else:
        q = img.convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        q.save(path, "PNG", optimize=True)
    return path


def draw_centered_text(draw, cx, cy, text, font, fill, stroke_fill=None, stroke_width=0):
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = cx - tw / 2 - bbox[0]
    y = cy - th / 2 - bbox[1]
    draw.text((x, y), text, font=font, fill=fill, stroke_fill=stroke_fill, stroke_width=stroke_width)


def gen_cobble_plaza():
    """Warm cream/sandy-beige cartoon cobblestone paving with tiny confetti specks."""
    rng = random.Random(42)
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (222, 198, 162))
    d = ImageDraw.Draw(img)
    palette = [
        (241, 224, 192), (235, 214, 179), (245, 232, 204),
        (229, 205, 168), (240, 218, 184), (224, 199, 161),
    ]
    # Tileable stone grid with slight jitter
    rows = 8
    cols = 6
    rh = h / rows
    cw = w / cols
    for r in range(rows):
        offset = (cw * 0.5) if (r % 2 == 1) else 0
        for c in range(-1, cols + 2):
            cx = c * cw + offset + rng.uniform(-3, 3)
            cy = r * rh + rh * 0.5 + rng.uniform(-2.5, 2.5)
            rx = cw * rng.uniform(0.39, 0.45)
            ry = rh * rng.uniform(0.36, 0.44)
            col = rng.choice(palette)
            border = (192, 168, 134)
            # Draw with wrapped edges for seamless tiling
            for dx in (-w, 0, w):
                for dy in (-h, 0, h):
                    if -60 < cx + dx < w + 60 and -60 < cy + dy < h + 60:
                        d.rounded_rectangle(
                            [cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry],
                            radius=8, fill=col, outline=border, width=2
                        )
                        d.rounded_rectangle(
                            [cx + dx - rx + 4, cy + dy - ry + 3, cx + dx + rx - 6, cy + dy + ry - 8],
                            radius=5, outline=(252, 241, 218), width=1
                        )
    # Subtle colorful confetti scraps matching classic 2-5.webp
    confetti_cols = [(245, 128, 165), (255, 224, 92), (112, 208, 128), (110, 186, 245)]
    for _ in range(18):
        x = rng.randint(6, w - 10)
        y = rng.randint(6, h - 10)
        cc = rng.choice(confetti_cols)
        d.rectangle([x, y, x + rng.randint(3, 5), y + rng.randint(2, 4)], fill=cc)
    save_png(img, "cobble_plaza.png", colors=48)


def gen_wood_planks_police():
    """Multi-tone diagonal warm tan/orange/reddish-brown wood planks (44-1.webp)."""
    rng = random.Random(11)
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (168, 98, 52))
    d = ImageDraw.Draw(img)
    tones = [
        (216, 152, 86), (198, 118, 62), (228, 174, 108),
        (184, 96, 54), (206, 134, 72), (194, 110, 58),
    ]
    plank_w = 24
    for i in range(-16, 24):
        x0 = i * plank_w
        col = tones[i % len(tones)]
        pts = [(x0, 0), (x0 + plank_w - 2, 0), (x0 + plank_w - 2 - h * 0.45, h), (x0 - h * 0.45, h)]
        d.polygon(pts, fill=col, outline=(120, 64, 32))
        # Subtle highlight grain
        mid = x0 + plank_w * 0.35
        d.line([(mid, 0), (mid - h * 0.45, h)], fill=(min(255, col[0] + 18), min(255, col[1] + 16), min(255, col[2] + 12)), width=1)
        # Nail dots
        for ny in (36, 128, 212):
            nx = x0 + plank_w * 0.5 - ny * 0.45 + rng.uniform(-1, 1)
            if 0 <= nx < w:
                d.ellipse([nx - 2, ny - 2, nx + 2, ny + 2], fill=(92, 48, 24))
    save_png(img, "wood_planks_police.png", colors=48)


def gen_wood_planks_press():
    """Deep plum/purple wood planks (45-1.webp)."""
    rng = random.Random(22)
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (88, 42, 72))
    d = ImageDraw.Draw(img)
    tones = [(128, 62, 104), (118, 54, 96), (138, 68, 112), (112, 50, 90)]
    ph = 32
    for r in range(h // ph):
        y0 = r * ph
        col = rng.choice(tones)
        d.rectangle([0, y0, w, y0 + ph - 2], fill=col)
        d.line([(0, y0 + ph - 2), (w, y0 + ph - 2)], fill=(72, 32, 58), width=2)
        d.line([(0, y0 + 2), (w, y0 + 2)], fill=(154, 82, 128), width=1)
        joint = (r * 97 + 40) % w
        d.line([(joint, y0), (joint, y0 + ph)], fill=(72, 32, 58), width=2)
        for dx in (joint - 8, joint + 8):
            x = dx % w
            d.ellipse([x - 2, y0 + ph // 2 - 2, x + 2, y0 + ph // 2 + 2], fill=(64, 28, 52))
    save_png(img, "wood_planks_press.png", colors=32)


def gen_wood_planks_guide():
    """Warm honey-brown vertical wood planks (46-1.webp)."""
    rng = random.Random(33)
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (138, 92, 42))
    d = ImageDraw.Draw(img)
    tones = [(178, 126, 58), (166, 114, 52), (188, 136, 66), (158, 108, 48)]
    pw = 32
    for c in range(w // pw):
        x0 = c * pw
        col = tones[c % len(tones)]
        d.rectangle([x0, 0, x0 + pw - 2, h], fill=col)
        d.line([(x0 + pw - 2, 0), (x0 + pw - 2, h)], fill=(108, 68, 28), width=2)
        d.line([(x0 + 3, 0), (x0 + 3, h)], fill=(202, 152, 82), width=1)
        jy = (c * 73 + 30) % h
        d.line([(x0, jy), (x0 + pw, jy)], fill=(108, 68, 28), width=2)
        for dy in (-10, 10):
            y = (jy + dy) % h
            d.ellipse([x0 + pw // 2 - 2, y - 2, x0 + pw // 2 + 2, y + 2], fill=(96, 60, 24))
    save_png(img, "wood_planks_guide.png", colors=32)


def gen_church_tiles():
    """Pale cream/ivory square chapel floor tiles (18.webp)."""
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (226, 224, 212))
    d = ImageDraw.Draw(img)
    step = 64
    for r in range(4):
        for c in range(4):
            alt = (r + c) % 2 == 0
            col = (242, 240, 229) if alt else (232, 229, 218)
            x0, y0 = c * step, r * step
            d.rectangle([x0 + 2, y0 + 2, x0 + step - 2, y0 + step - 2], fill=col)
            d.rectangle([x0 + 5, y0 + 5, x0 + step - 5, y0 + step - 5], outline=(250, 248, 240), width=1)
            d.rectangle([x0, y0, x0 + step, y0 + step], outline=(188, 184, 170), width=2)
    save_png(img, "church_tiles.png", colors=24)


def gen_church_carpet():
    """Rich crimson carpet runner with golden border & mole crest (18.webp)."""
    w, h = 256, 512
    img = Image.new("RGB", (w, h), (186, 36, 46))
    d = ImageDraw.Draw(img)
    # Border bands
    d.rectangle([8, 0, 26, h], fill=(238, 194, 72))
    d.rectangle([w - 26, 0, w - 8, h], fill=(238, 194, 72))
    d.rectangle([30, 0, 36, h], fill=(252, 222, 128))
    d.rectangle([w - 36, 0, w - 30, h], fill=(252, 222, 128))
    # Subtle damask center shading
    d.rectangle([42, 0, w - 42, h], fill=(172, 30, 42))
    # Golden floral crest in center
    cx, cy = w // 2, h // 2
    d.ellipse([cx - 58, cy - 58, cx + 58, cy + 58], outline=(242, 198, 76), width=5)
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], outline=(228, 168, 58), width=3)
    # Cute stylized crown/cross emblem inside
    d.polygon([(cx, cy - 34), (cx + 22, cy - 8), (cx + 12, cy + 28), (cx - 12, cy + 28), (cx - 22, cy - 8)], fill=(236, 188, 66))
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(186, 36, 46))
    # Repeating corner flourishes
    for fy in (90, h - 90):
        d.polygon([(cx, fy - 20), (cx + 26, fy), (cx, fy + 20), (cx - 26, fy)], outline=(238, 194, 72), width=4)
    save_png(img, "church_carpet.png", colors=32)


def gen_stained_glass_center():
    """Golden sunbeam stained glass with cute Lamu silhouette (18.webp)."""
    w, h = 256, 384
    img = Image.new("RGB", (w, h), (48, 86, 168))
    d = ImageDraw.Draw(img)
    cx, cy = w // 2, int(h * 0.62)
    # Radiating sunbeams
    beam_cols = [(255, 224, 92), (255, 196, 68), (255, 240, 148), (112, 208, 128)]
    for i in range(12):
        a0 = math.pi + i * (math.pi / 12)
        a1 = a0 + (math.pi / 12)
        r = 290
        pts = [
            (cx, cy),
            (cx + math.cos(a0) * r, cy + math.sin(a0) * r),
            (cx + math.cos(a1) * r, cy + math.sin(a1) * r),
        ]
        d.polygon(pts, fill=beam_cols[i % 3], outline=(62, 52, 42))
    # Lower green hills
    d.ellipse([-60, int(h * 0.66), w + 60, h + 80], fill=(92, 186, 86), outline=(58, 50, 42), width=5)
    d.rectangle([0, int(h * 0.85), w, h], fill=(74, 164, 72), outline=(58, 50, 42), width=4)
    # Golden arch halo around Lamu
    d.ellipse([cx - 66, cy - 66, cx + 66, cy + 66], fill=(255, 248, 186), outline=(112, 82, 32), width=5)
    # Cute golden Lamu round silhouette with leaf sprout
    d.ellipse([cx - 42, cy - 38, cx + 42, cy + 44], fill=(255, 214, 76), outline=(138, 92, 24), width=4)
    d.polygon([(cx, cy - 36), (cx - 18, cy - 68), (cx - 2, cy - 52)], fill=(96, 196, 78), outline=(52, 92, 42))
    d.polygon([(cx, cy - 36), (cx + 18, cy - 68), (cx + 2, cy - 52)], fill=(122, 214, 88), outline=(52, 92, 42))
    # Lead lattice grid
    for y in range(48, h, 56):
        d.line([(0, y), (w, y)], fill=(54, 48, 44), width=4)
    for x in (0, 64, 192, w):
        d.line([(x, 0), (x, h)], fill=(54, 48, 44), width=4)
    # Colored outer frame border
    frame_cols = [(232, 76, 82), (76, 172, 242), (108, 212, 102), (255, 208, 72)]
    for i in range(12):
        y0 = i * (h // 12)
        c = frame_cols[i % 4]
        d.rectangle([0, y0, 18, y0 + h // 12], fill=c, outline=(54, 48, 44), width=2)
        d.rectangle([w - 18, y0, w, y0 + h // 12], fill=c, outline=(54, 48, 44), width=2)
    save_png(img, "stained_glass_center.png", colors=48)


def gen_stained_glass_side():
    """Colorful blue/green/yellow/red Gothic mosaic stained glass (18.webp)."""
    w, h = 192, 384
    img = Image.new("RGB", (w, h), (78, 162, 232))
    d = ImageDraw.Draw(img)
    cols = [
        (78, 176, 242), (252, 214, 72), (108, 208, 108),
        (238, 86, 98), (168, 128, 224), (252, 168, 72),
    ]
    cw, ch = 32, 48
    for r in range(h // ch):
        for c in range(w // cw):
            x0, y0 = c * cw, r * ch
            color = cols[(r * 3 + c * 2) % len(cols)]
            d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=color, outline=(54, 48, 44), width=4)
            if (r + c) % 2 == 0:
                d.polygon(
                    [(x0 + cw // 2, y0 + 8), (x0 + cw - 7, y0 + ch // 2), (x0 + cw // 2, y0 + ch - 8), (x0 + 7, y0 + ch // 2)],
                    fill=cols[(r + c + 3) % len(cols)], outline=(54, 48, 44)
                )
    save_png(img, "stained_glass_side.png", colors=32)


def gen_sign_rescue():
    """Curved red banner reading RESCUE in crisp white letters (2-5.webp)."""
    w, h = 384, 128
    img = Image.new("RGB", (w, h), (222, 52, 62))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=24, fill=(228, 56, 66), outline=(255, 226, 208), width=8)
    d.rounded_rectangle([18, 18, w - 18, h - 18], radius=16, outline=(182, 32, 42), width=3)
    draw_centered_text(d, w // 2, h // 2 - 2, "RESCUE", get_font(68), (255, 255, 255), stroke_fill=(136, 22, 34), stroke_width=5)
    save_png(img, "sign_rescue.png", colors=32)


def gen_sign_bank():
    """Lime-green BANK banner with red/gold coin styling (2-5.webp)."""
    w, h = 384, 128
    img = Image.new("RGB", (w, h), (192, 92, 42))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=22, fill=(142, 62, 32), outline=(244, 198, 76), width=8)
    draw_centered_text(d, w // 2, h // 2, "BANK", get_font(78), (156, 232, 76), stroke_fill=(54, 96, 22), stroke_width=7)
    save_png(img, "sign_bank.png", colors=32)


def gen_sign_police_crest():
    """Gold-bordered shield with mole silhouette and MOLE banner (2-5.webp)."""
    w, h = 256, 256
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Shield polygon
    pts = [(128, 12), (230, 48), (218, 154), (128, 240), (38, 154), (26, 48)]
    d.polygon(pts, fill=(246, 206, 68), outline=(112, 72, 22))
    inner = [(128, 26), (214, 58), (204, 146), (128, 222), (52, 146), (42, 58)]
    d.polygon(inner, fill=(92, 118, 148), outline=(62, 78, 102))
    # Cute mole silhouette
    d.ellipse([86, 62, 170, 146], fill=(238, 242, 248))
    d.ellipse([112, 104, 144, 130], fill=(228, 86, 86))
    d.ellipse([104, 86, 116, 100], fill=(42, 48, 58))
    d.ellipse([140, 86, 152, 100], fill=(42, 48, 58))
    # Banner
    d.rounded_rectangle([38, 146, 218, 198], radius=12, fill=(244, 204, 72), outline=(92, 58, 18), width=5)
    draw_centered_text(d, 128, 172, "MOLE", get_font(42), (48, 62, 92), stroke_fill=(255, 255, 255), stroke_width=2)
    save_png(img, "sign_police_crest.png", colors=48)


def gen_sign_new_report():
    """Dark green chalkboard NEW REPORT with pinned notice paper (2-5.webp)."""
    w, h = 256, 128
    img = Image.new("RGB", (w, h), (146, 98, 54))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w - 4, h - 4], radius=12, fill=(138, 92, 48), outline=(88, 54, 24), width=4)
    d.rectangle([16, 16, w - 16, h - 16], fill=(42, 82, 58), outline=(28, 54, 38), width=3)
    d.text((28, 24), "NEW", font=get_font(26), fill=(255, 224, 92))
    d.text((28, 56), "REPORT", font=get_font(24), fill=(228, 242, 232))
    # Pinned white notice
    d.rectangle([168, 30, 226, 98], fill=(248, 244, 232), outline=(182, 172, 154), width=2)
    for ly in (46, 58, 70, 82):
        d.line([(178, ly), (216, ly)], fill=(120, 120, 120), width=2)
    d.ellipse([193, 24, 203, 34], fill=(236, 72, 72))
    save_png(img, "sign_new_report.png", colors=32)


def gen_sign_moly():
    """Cream scroll sign reading MOLE (Newspaper Office exterior)."""
    w, h = 256, 128
    img = Image.new("RGB", (w, h), (242, 222, 174))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 12, w - 6, h - 12], radius=22, fill=(248, 232, 188), outline=(156, 102, 42), width=8)
    d.rounded_rectangle([18, 24, w - 18, h - 24], radius=14, outline=(206, 154, 78), width=3)
    draw_centered_text(d, w // 2, h // 2, "MOLE", get_font(62), (178, 86, 32), stroke_fill=(255, 248, 224), stroke_width=3)
    save_png(img, "sign_moly.png", colors=32)


def gen_sign_police_board():
    """警署公告栏 with pinned notice and 值班表 grid (44-1.webp)."""
    w, h = 384, 256
    img = Image.new("RGB", (w, h), (194, 152, 92))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w - 4, h - 4], radius=16, fill=(176, 132, 74), outline=(112, 74, 34), width=8)
    # Header plaque
    d.rounded_rectangle([48, 12, w - 48, 66], radius=12, fill=(228, 184, 108), outline=(118, 76, 32), width=4)
    draw_centered_text(d, w // 2, 38, "警署公告栏", get_font(34), (82, 44, 16))
    # Corkboard area
    d.rectangle([24, 76, w - 24, h - 24], fill=(212, 178, 122), outline=(128, 86, 42), width=3)
    # Left pinned memo
    d.rectangle([42, 94, 142, 188], fill=(252, 240, 198), outline=(168, 142, 96), width=2)
    draw_centered_text(d, 92, 114, "巡逻通知", get_font(18), (156, 62, 42))
    for ly in (134, 150, 166):
        d.line([(54, ly), (128, ly)], fill=(142, 126, 98), width=2)
    d.ellipse([86, 88, 98, 100], fill=(228, 62, 62))
    # Right 值班表
    d.rectangle([172, 90, 342, 218], fill=(248, 250, 252), outline=(128, 136, 148), width=2)
    draw_centered_text(d, 257, 112, "值班表", get_font(26), (48, 64, 96))
    for r in range(4):
        y = 132 + r * 20
        d.line([(184, y), (330, y)], fill=(112, 124, 138), width=2)
    for c in range(5):
        x = 184 + c * 36
        d.line([(x, 132), (x, 212)], fill=(112, 124, 138), width=2)
    save_png(img, "sign_police_board.png", colors=48)


def gen_sign_police_portrait():
    """Framed portrait of Chief Ai'er in police uniform (44-1.webp)."""
    w, h = 192, 256
    img = Image.new("RGB", (w, h), (112, 58, 28))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, w - 14, h - 14], fill=(238, 224, 198), outline=(182, 136, 68), width=4)
    # Officer shoulders
    d.ellipse([36, 158, 156, 250], fill=(42, 52, 68))
    d.line([(72, 174), (132, 232)], fill=(248, 248, 248), width=10)
    # Head & mole features
    d.ellipse([54, 86, 138, 174], fill=(228, 234, 242), outline=(62, 68, 78), width=3)
    d.ellipse([66, 126, 126, 170], fill=(252, 244, 228))
    d.ellipse([80, 128, 112, 154], fill=(232, 72, 72))
    d.ellipse([74, 108, 86, 122], fill=(32, 36, 44))
    d.ellipse([106, 108, 118, 122], fill=(32, 36, 44))
    # Tall silver police helmet
    d.polygon([(64, 96), (96, 30), (128, 96)], fill=(192, 206, 222), outline=(72, 82, 98))
    d.rectangle([60, 86, 132, 102], fill=(46, 56, 72))
    d.ellipse([88, 60, 104, 78], fill=(246, 202, 68))
    save_png(img, "sign_police_portrait.png", colors=48)


def gen_sign_police_emblem():
    """Round blue POLICE emblem (44-1.webp)."""
    w, h = 192, 192
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([10, 10, w - 10, h - 10], fill=(82, 168, 238), outline=(255, 255, 255), width=8)
    d.ellipse([26, 26, w - 26, h - 26], fill=(48, 124, 204), outline=(246, 208, 76), width=5)
    draw_centered_text(d, 96, 96, "POLICE", get_font(36), (255, 255, 255), stroke_fill=(28, 62, 112), stroke_width=4)
    save_png(img, "sign_police_emblem.png", colors=32)


def gen_sign_mole_reporter():
    """Colorful pastel Mole Reporter poster (45-1.webp)."""
    w, h = 384, 192
    img = Image.new("RGB", (w, h), (168, 86, 38))
    d = ImageDraw.Draw(img)
    # Pastel rainbow interior
    d.rectangle([16, 16, w - 16, h - 16], fill=(252, 236, 148))
    d.polygon([(16, 16), (200, 16), (16, 140)], fill=(142, 224, 248))
    d.polygon([(w - 16, 16), (w - 16, h - 16), (180, h - 16)], fill=(252, 162, 198))
    d.polygon([(16, 140), (180, h - 16), (16, h - 16)], fill=(156, 232, 168))
    d.text((34, 34), "Mole", font=get_font(62), fill=(255, 196, 48), stroke_fill=(136, 72, 24), stroke_width=4)
    d.text((92, 98), "Reporter", font=get_font(56), fill=(238, 86, 128), stroke_fill=(112, 32, 58), stroke_width=4)
    save_png(img, "sign_mole_reporter.png", colors=48)


def gen_sign_archive_drawers():
    """Sage-green archive drawers labeled 2008.3-2008.12 .. 2015.1-2015.12 (45-1.webp)."""
    w, h = 512, 256
    img = Image.new("RGB", (w, h), (112, 152, 118))
    d = ImageDraw.Draw(img)
    labels = [
        ["2008.3-2008.12", "2009.1-2009.12", "2010.1-2010.12"],
        ["2011.1-2011.12", "2012.1-2012.12", "2013.1-2013.12"],
        ["2014.1-2014.12", "2015.1-2015.12", "摩尔特刊库"],
    ]
    cw, rh = w // 3, h // 3
    font = get_font(16)
    for r in range(3):
        for c in range(3):
            x0, y0 = c * cw, r * rh
            d.rectangle([x0 + 6, y0 + 6, x0 + cw - 6, y0 + rh - 6], fill=(148, 192, 148), outline=(82, 114, 86), width=4)
            # Label card
            d.rounded_rectangle([x0 + 18, y0 + 26, x0 + cw - 18, y0 + rh - 26], radius=8, fill=(246, 224, 122), outline=(112, 92, 42), width=3)
            draw_centered_text(d, x0 + cw // 2, y0 + rh // 2, labels[r][c], font, (68, 52, 24))
    save_png(img, "sign_archive_drawers.png", colors=32)


def gen_sign_mushroom_board():
    """热心蘑菇板 with 6 pinned white notices & SMC emblem (46-1.webp)."""
    w, h = 384, 256
    img = Image.new("RGB", (w, h), (156, 112, 62))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([10, 10, w - 10, h - 10], radius=36, fill=(186, 138, 78), outline=(112, 74, 34), width=8)
    # Two colorful background blobs (magenta left, cyan right)
    d.ellipse([36, 76, 206, 224], fill=(214, 72, 178))
    d.ellipse([178, 76, 348, 224], fill=(58, 184, 238))
    # Header banner
    d.rounded_rectangle([54, 18, w - 54, 68], radius=18, fill=(252, 198, 62), outline=(136, 74, 22), width=4)
    draw_centered_text(d, w // 2, 42, "热心蘑菇板", get_font(34), (255, 255, 255), stroke_fill=(136, 68, 18), stroke_width=4)
    # 6 pinned white notes
    for r in range(2):
        for c in range(3):
            nx = 64 + c * 92
            ny = 86 + r * 68
            d.rectangle([nx, ny, nx + 64, ny + 54], fill=(252, 250, 244), outline=(168, 158, 142), width=2)
            for ly in range(ny + 14, ny + 46, 10):
                d.line([(nx + 10, ly), (nx + 52, ly)], fill=(138, 138, 142), width=2)
            d.ellipse([nx + 27, ny - 5, nx + 37, ny + 5], fill=(242, 82, 82))
    save_png(img, "sign_mushroom_board.png", colors=48)


def gen_sign_medal_exchange():
    """文明勋章兑换处 wooden plaque (46-1.webp)."""
    w, h = 256, 128
    img = Image.new("RGB", (w, h), (168, 108, 48))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=20, fill=(224, 168, 92), outline=(124, 72, 28), width=6)
    draw_centered_text(d, w // 2, 44, "文明勋章", get_font(40), (255, 250, 232), stroke_fill=(136, 62, 18), stroke_width=4)
    draw_centered_text(d, w // 2, 88, "兑换处", get_font(36), (255, 232, 122), stroke_fill=(136, 62, 18), stroke_width=4)
    save_png(img, "sign_medal_exchange.png", colors=32)


def gen_mats_and_nameplates():
    # Blue SMC doormat
    w, h = 256, 128
    img = Image.new("RGB", (w, h), (242, 246, 252))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([8, 8, w - 8, h - 8], radius=16, fill=(248, 250, 255), outline=(42, 92, 178), width=10)
    draw_centered_text(d, w // 2, h // 2, "SMC", get_font(76), (48, 108, 206), stroke_fill=(24, 58, 122), stroke_width=4)
    save_png(img, "mat_smc.png", colors=24)

    # Cream/brown oval NEW doormat
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([6, 6, w - 6, h - 6], fill=(238, 224, 198), outline=(146, 118, 82), width=8)
    d.ellipse([20, 20, w - 20, h - 20], outline=(188, 162, 126), width=4)
    draw_centered_text(d, w // 2, h // 2, "NEW", get_font(66), (138, 112, 76), stroke_fill=(255, 248, 232), stroke_width=2)
    save_png(img, "mat_new.png", colors=24)

    # Nameplates & directional signs
    plates = [
        ("plate_aier.png", "艾尔警官", (42, 52, 68), (255, 248, 232), (242, 202, 72)),
        ("plate_tutu.png", "兔兔主编", (186, 68, 118), (255, 255, 255), (252, 214, 102)),
        ("plate_jessie.png", "杰西", (52, 118, 178), (255, 255, 255), (248, 214, 92)),
        ("sign_farm.png", "阳光牧场", (222, 172, 72), (92, 48, 16), (136, 84, 28)),
        ("sign_castle.png", "摩尔城堡", (222, 172, 72), (92, 48, 16), (136, 84, 28)),
        ("sign_pumpkin.png", "南瓜赛跑", (248, 204, 72), (112, 54, 18), (168, 96, 24)),
    ]
    for fname, text, bg, fg, border in plates:
        im = Image.new("RGB", (256, 96), bg)
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([4, 4, 252, 92], radius=14, fill=bg, outline=border, width=6)
        draw_centered_text(dr, 128, 48, text, get_font(44), fg)
        save_png(im, fname, colors=24)


def gen_roof_shingles(filename, base_rgb, hi_rgb, dark_rgb, stroke_rgb):
    """Seamless tiled cartoon scalloped roof shingles."""
    w, h = 256, 256
    img = Image.new("RGB", (w, h), dark_rgb)
    d = ImageDraw.Draw(img)
    rows = 6
    cols = 6
    rh = h / rows
    cw = w / cols
    for r in range(-1, rows + 1):
        off = (cw * 0.5) if (r % 2 == 1) else 0.0
        y_top = r * rh
        for c in range(-1, cols + 2):
            cx = c * cw + off
            # Slight per-tile shade variation
            shade = ((r * 7 + c * 3) % 3) - 1
            col = tuple(max(0, min(255, base_rgb[k] + shade * 10)) for k in range(3))
            # Draw scalloped bottom tile (rectangle + semicircular bottom)
            x0, x1 = cx - cw * 0.52, cx + cw * 0.52
            y0, y1 = y_top, y_top + rh * 1.18
            for dx in (-w, 0, w):
                for dy in (-h, 0, h):
                    if -64 < cx + dx < w + 64 and -64 < y0 + dy < h + 64:
                        d.pieslice([x0 + dx, y0 + dy - rh * 0.25, x1 + dx, y1 + dy], 0, 180, fill=col, outline=stroke_rgb, width=3)
                        d.rectangle([x0 + dx, y0 + dy, x1 + dx, y0 + dy + rh * 0.52], fill=col)
                        d.line([(x0 + dx, y0 + dy), (x0 + dx, y0 + dy + rh * 0.52)], fill=stroke_rgb, width=2)
                        d.line([(x1 + dx, y0 + dy), (x1 + dx, y0 + dy + rh * 0.52)], fill=stroke_rgb, width=2)
                        # Highlight arc near bottom edge
                        d.arc([x0 + dx + 5, y0 + dy - rh * 0.15, x1 + dx - 5, y1 + dy - 5], 20, 160, fill=hi_rgb, width=3)
    save_png(img, filename, colors=24)


def gen_wall_stone_blocks():
    """Cartoon gray-blue stone masonry blocks for Police Station & Guide House."""
    rng = random.Random(77)
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (104, 118, 136))
    d = ImageDraw.Draw(img)
    palette = [
        (148, 166, 188), (138, 156, 178), (158, 174, 196),
        (132, 148, 170), (164, 180, 198),
    ]
    rows = 6
    rh = h / rows
    for r in range(rows):
        y0 = r * rh
        cols = 4
        cw = w / cols
        off = (cw * 0.5) if (r % 2 == 1) else 0.0
        for c in range(-1, cols + 2):
            x0 = c * cw + off
            col = rng.choice(palette)
            for dx in (-w, 0, w):
                if -80 < x0 + dx < w + 80:
                    d.rounded_rectangle(
                        [x0 + dx + 3, y0 + 3, x0 + dx + cw - 3, y0 + rh - 3],
                        radius=7, fill=col, outline=(86, 98, 116), width=2
                    )
                    d.line([(x0 + dx + 8, y0 + 7), (x0 + dx + cw - 10, y0 + 7)], fill=(186, 200, 218), width=2)
    save_png(img, "wall_stone_blocks.png", colors=24)


def gen_tower_lancet_glass():
    """Arched stained-glass church tower lancet window (2-5.webp)."""
    w, h = 128, 256
    img = Image.new("RGB", (w, h), (96, 174, 232))
    d = ImageDraw.Draw(img)
    # Soft sky gradient panes
    for y in range(h):
        t = y / float(h)
        r = int(146 + 80 * t)
        g = int(214 + 34 * t)
        b = int(248 - 10 * t)
        d.line([(0, y), (w, y)], fill=(r, g, b))
    # Colorful red/orange border panes like 2-5.webp
    for i in range(8):
        y0 = i * (h // 8)
        c = (232, 92, 68) if i % 2 == 0 else (246, 176, 72)
        d.rectangle([0, y0, 16, y0 + h // 8], fill=c, outline=(72, 92, 118), width=2)
        d.rectangle([w - 16, y0, w, y0 + h // 8], fill=c, outline=(72, 92, 118), width=2)
    # White/gray mullions
    d.rectangle([w // 2 - 4, 0, w // 2 + 4, h], fill=(238, 242, 248), outline=(92, 112, 136), width=2)
    for y in (58, 118, 178, 236):
        d.rectangle([0, y - 4, w, y + 4], fill=(238, 242, 248), outline=(92, 112, 136), width=2)
    # Arched top highlight
    d.arc([8, 8, w - 8, 96], 180, 360, fill=(255, 255, 255), width=4)
    save_png(img, "tower_lancet_glass.png", colors=32)


def gen_win_police_mountain():
    """Sunny green trees & snow-capped mountains seen through Police back-left window (44-1.webp)."""
    w, h = 256, 192
    img = Image.new("RGB", (w, h), (118, 196, 246))
    d = ImageDraw.Draw(img)
    # Sky gradient
    for y in range(h):
        t = y / float(h)
        d.line([(0, y), (w, y)], fill=(int(106 + 85 * t), int(188 + 52 * t), int(246)))
    # Fluffy clouds
    for cx, cy, rx, ry in [(52, 42, 34, 14), (168, 34, 42, 16), (222, 54, 28, 12)]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(246, 252, 255))
    # Distant snow-capped mountains
    d.polygon([(-10, 142), (62, 46), (138, 142)], fill=(148, 176, 212), outline=(108, 138, 176))
    d.polygon([(38, 78), (62, 46), (86, 80), (72, 74), (62, 84), (50, 72)], fill=(248, 252, 255))
    d.polygon([(92, 142), (186, 30), (266, 142)], fill=(134, 164, 204), outline=(98, 128, 168))
    d.polygon([(156, 68), (186, 30), (218, 72), (200, 62), (184, 78), (170, 64)], fill=(250, 254, 255))
    # Warm sunbeam diagonal
    d.polygon([(0, 0), (88, 0), (156, 192), (48, 192)], fill=(238, 248, 212))
    # Re-draw mountain peak subtly over sunbeam edge
    d.polygon([(92, 148), (186, 34), (266, 148)], fill=(138, 168, 206))
    d.polygon([(156, 70), (186, 34), (216, 74), (198, 64), (184, 80), (170, 66)], fill=(250, 254, 255))
    # Lush layered cartoon green treetops in foreground
    tree_back = [(26, 136, 44), (82, 118, 50), (146, 110, 54), (206, 126, 48), (248, 142, 42)]
    for cx, cy, r in tree_back:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(64, 164, 52), outline=(42, 116, 36), width=3)
    tree_front = [(16, 168, 46), (72, 152, 48), (128, 148, 52), (188, 158, 48), (238, 172, 46)]
    for cx, cy, r in tree_front:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(96, 198, 66), outline=(52, 134, 42), width=3)
        d.ellipse([cx - r * 0.55, cy - r * 0.65, cx + r * 0.25, cy - r * 0.1], fill=(142, 224, 92))
    # Wooden window pane mullion on right
    d.rectangle([w - 34, 0, w - 24, h], fill=(168, 102, 48), outline=(104, 58, 24), width=2)
    d.rectangle([w - 24, h // 2 - 5, w, h // 2 + 5], fill=(168, 102, 48), outline=(104, 58, 24), width=2)
    save_png(img, "win_police_mountain.png", colors=48)


def gen_sign_press_growth():
    """Tall growth-chart poster with cute Mole reporter for Press left wall (45-1.webp)."""
    w, h = 128, 256
    img = Image.new("RGB", (w, h), (236, 244, 252))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w - 4, h - 4], radius=10, fill=(238, 246, 254), outline=(142, 168, 196), width=4)
    # Ruler ticks along left side
    for i in range(20):
        y = 22 + i * 11
        lw = 24 if i % 5 == 0 else 14
        d.line([(12, y), (12 + lw, y)], fill=(82, 108, 138), width=2)
    # Cute standing blue-hat Mole reporter on right
    cx = 80
    # Body
    d.ellipse([cx - 22, 148, cx + 22, 212], fill=(92, 176, 112), outline=(48, 88, 62), width=3)
    d.ellipse([cx - 18, 200, cx - 2, 224], fill=(66, 132, 214))
    d.ellipse([cx + 2, 200, cx + 18, 224], fill=(66, 132, 214))
    # Head
    d.ellipse([cx - 24, 96, cx + 24, 152], fill=(116, 178, 228), outline=(52, 86, 128), width=3)
    d.ellipse([cx - 16, 116, cx + 16, 148], fill=(252, 242, 224))
    d.ellipse([cx - 10, 120, cx + 10, 136], fill=(232, 76, 76))
    # Tall reporter hat
    d.ellipse([cx - 24, 58, cx + 24, 104], fill=(242, 226, 176), outline=(126, 98, 52), width=3)
    d.rectangle([cx - 28, 96, cx + 28, 106], fill=(228, 188, 96), outline=(126, 98, 52), width=2)
    save_png(img, "sign_press_growth.png", colors=32)


def gen_church_lamu_medallion():
    """Gold-rimmed oval Lamu medallion for Church interior front pillars (18.webp)."""
    w, h = 128, 128
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 4, w - 4, h - 4], fill=(246, 204, 68), outline=(146, 96, 22), width=5)
    d.ellipse([14, 14, w - 14, h - 14], fill=(78, 122, 168), outline=(255, 236, 146), width=3)
    # Cute yellow Lamu with twin green leaves
    d.ellipse([32, 42, 96, 106], fill=(255, 222, 76), outline=(156, 102, 20), width=3)
    d.polygon([(64, 44), (44, 16), (62, 32)], fill=(96, 206, 78), outline=(48, 102, 38))
    d.polygon([(64, 44), (84, 16), (66, 32)], fill=(124, 222, 92), outline=(48, 102, 38))
    # Eyes & rosy cheeks
    d.ellipse([46, 62, 56, 76], fill=(42, 36, 32))
    d.ellipse([72, 62, 82, 76], fill=(42, 36, 32))
    d.ellipse([40, 78, 50, 86], fill=(248, 132, 142))
    d.ellipse([78, 78, 88, 86], fill=(248, 132, 142))
    save_png(img, "church_lamu_medallion.png", colors=32)


def gen_sign_police_cert():
    """Framed parchment honor certificate with red wax seal (44-1.webp)."""
    w, h = 192, 128
    img = Image.new("RGB", (w, h), (178, 126, 54))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w - 4, h - 4], radius=10, fill=(214, 164, 78), outline=(118, 76, 28), width=5)
    d.rectangle([16, 16, w - 16, h - 16], fill=(252, 242, 212), outline=(168, 136, 82), width=2)
    draw_centered_text(d, w // 2, 38, "SMC 荣誉", get_font(22), (146, 68, 28))
    for ly in (60, 74, 88):
        d.line([(34, ly), (w - 58, ly)], fill=(142, 122, 92), width=2)
    # Red wax seal
    d.ellipse([w - 52, 72, w - 26, 98], fill=(218, 52, 58), outline=(146, 24, 30), width=2)
    save_png(img, "sign_police_cert.png", colors=24)


def gen_mush_spots_orange():
    """Warm orange mushroom cap texture with cream polka spots (46-1.webp)."""
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (238, 122, 36))
    d = ImageDraw.Draw(img)
    # Radial-ish warm highlight gradient stripes
    for y in range(h):
        t = y / float(h)
        r = int(248 - 28 * t)
        g = int(146 - 44 * t)
        b = int(42 - 14 * t)
        d.line([(0, y), (w, y)], fill=(r, g, b))
    spots = [
        (42, 54, 24), (124, 44, 20), (206, 62, 26),
        (78, 128, 28), (174, 136, 22), (26, 188, 20),
        (118, 198, 26), (218, 194, 24),
    ]
    for sx, sy, sr in spots:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(254, 236, 182), outline=(206, 94, 22), width=3)
    save_png(img, "mush_spots_orange.png", colors=24)


def gen_sign_guide_podium():
    """向导小桌 front label + '?' sign (46-1.webp)."""
    w, h = 256, 96
    img = Image.new("RGB", (w, h), (242, 246, 252))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w - 4, h - 4], radius=14, fill=(248, 250, 254), outline=(56, 148, 212), width=6)
    draw_centered_text(d, w // 2, h // 2, "向导小桌", get_font(42), (42, 108, 178))
    save_png(img, "sign_guide_podium.png", colors=24)


def gen_plaza_medallion():
    """Golden-cream & sky-blue circular radial compass/star mosaic inlay for central plaza."""
    w, h = 384, 384
    cx, cy = w // 2, h // 2
    img = Image.new("RGB", (w, h), (232, 212, 176))
    d = ImageDraw.Draw(img)
    # Outer cream stone border ring
    d.ellipse([6, 6, w - 6, h - 6], fill=(244, 228, 194), outline=(176, 152, 118), width=6)
    # Sky-blue decorative ring with 16 stone segments
    d.ellipse([24, 24, w - 24, h - 24], fill=(96, 178, 236), outline=(238, 194, 78), width=6)
    for i in range(16):
        a = i * math.tau / 16.0
        x0, y0 = cx + math.cos(a) * 116, cy + math.sin(a) * 116
        x1, y1 = cx + math.cos(a) * 168, cy + math.sin(a) * 168
        d.line([(x0, y0), (x1, y1)], fill=(238, 218, 172), width=3)
    # Inner golden-cream stone field
    d.ellipse([68, 68, w - 68, h - 68], fill=(248, 236, 204), outline=(228, 176, 62), width=7)
    # 8-point radial golden & sky-blue compass star
    for i in range(8):
        a = i * math.tau / 8.0
        a_l = a - 0.24
        a_r = a + 0.24
        r_out = 116 if i % 2 == 0 else 96
        fill_c = (244, 192, 64) if i % 2 == 0 else (112, 190, 242)
        pts = [
            (cx, cy),
            (cx + math.cos(a_l) * 42, cy + math.sin(a_l) * 42),
            (cx + math.cos(a) * r_out, cy + math.sin(a) * r_out),
            (cx + math.cos(a_r) * 42, cy + math.sin(a_r) * 42),
        ]
        d.polygon(pts, fill=fill_c, outline=(168, 126, 52))
    # Central sunny medallion disc + 4-point sparkle heart-star
    d.ellipse([cx - 48, cy - 48, cx + 48, cy + 48], fill=(255, 246, 218), outline=(232, 176, 56), width=5)
    star_pts = []
    for i in range(10):
        a = i * math.pi / 5.0 - math.pi / 2.0
        rr = 32 if i % 2 == 0 else 14
        star_pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(star_pts, fill=(244, 118, 146), outline=(186, 64, 92))
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 224, 92))
    save_png(img, "plaza_medallion.png", colors=48)


def gen_news_frontpage():
    """Crisp colorful 《摩尔时报》 front-page cover texture for newspaper stack & wall."""
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (250, 244, 226))
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, w - 6, h - 6], fill=(252, 246, 230), outline=(136, 112, 82), width=4)
    # Bold crimson masthead
    d.rectangle([14, 14, w - 14, 68], fill=(214, 48, 62), outline=(146, 24, 34), width=3)
    draw_centered_text(d, w // 2, 40, "摩尔时报", get_font(40), (255, 242, 186), stroke_fill=(112, 18, 26), stroke_width=3)
    # Sub-banner
    d.rectangle([14, 72, w - 14, 92], fill=(246, 214, 108))
    draw_centered_text(d, w // 2, 82, "第108期 · 爱心广场特刊", get_font(15), (96, 48, 18))
    # Colorful hero illustration (left-top)
    d.rectangle([16, 100, 148, 194], fill=(122, 202, 248), outline=(72, 92, 118), width=3)
    d.rectangle([16, 166, 148, 194], fill=(102, 196, 86))
    # Mini Heart Church twin green spires in photo
    d.rectangle([38, 134, 64, 174], fill=(248, 246, 242), outline=(120, 128, 136), width=2)
    d.rectangle([76, 134, 102, 174], fill=(248, 246, 242), outline=(120, 128, 136), width=2)
    d.polygon([(34, 134), (51, 108), (68, 134)], fill=(54, 176, 78))
    d.polygon([(72, 134), (89, 108), (106, 134)], fill=(54, 176, 78))
    # Cute yellow Lamu in foreground of photo
    d.ellipse([104, 148, 136, 180], fill=(255, 216, 68), outline=(156, 102, 22), width=2)
    d.polygon([(120, 148), (112, 134), (122, 142)], fill=(86, 196, 72))
    d.polygon([(120, 148), (128, 134), (118, 142)], fill=(116, 216, 86))
    # Right-side headline & article columns
    d.rectangle([156, 100, w - 16, 126], fill=(64, 138, 206))
    draw_centered_text(d, 198, 113, "头条速递", get_font(16), (255, 255, 255))
    for ly in range(136, 194, 11):
        d.line([(158, ly), (w - 20, ly)], fill=(96, 88, 76), width=3)
    # Bottom columns
    d.line([(16, 204), (w - 16, 204)], fill=(168, 148, 118), width=2)
    for col_x in (18, 134):
        for ly in (214, 226, 238):
            d.line([(col_x, ly), (col_x + 102, ly)], fill=(112, 104, 92), width=3)
    save_png(img, "news_frontpage.png", colors=48)


def gen_news_cover_2():
    """Second classic framed Mole Times cover for Press office wall."""
    w, h = 192, 256
    img = Image.new("RGB", (w, h), (248, 244, 232))
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, w - 6, h - 6], fill=(252, 248, 236), outline=(126, 102, 72), width=4)
    d.rectangle([14, 14, w - 14, 60], fill=(48, 126, 206), outline=(28, 74, 136), width=3)
    draw_centered_text(d, w // 2, 36, "摩尔时报", get_font(32), (255, 236, 126), stroke_fill=(24, 52, 98), stroke_width=2)
    d.rectangle([14, 66, w - 14, 86], fill=(252, 188, 76))
    draw_centered_text(d, w // 2, 76, "拉姆运动会特刊", get_font(15), (108, 48, 18))
    # Sunny meadow illustration with cute Lamu + golden trophy
    d.rectangle([18, 94, w - 18, 192], fill=(138, 212, 252), outline=(68, 96, 126), width=3)
    d.rectangle([18, 160, w - 18, 192], fill=(98, 196, 82))
    d.ellipse([42, 126, 98, 180], fill=(255, 216, 68), outline=(156, 98, 22), width=3)
    d.ellipse([56, 144, 64, 154], fill=(42, 36, 32))
    d.ellipse([76, 144, 84, 154], fill=(42, 36, 32))
    d.polygon([(70, 126), (58, 106), (70, 118)], fill=(86, 198, 72))
    d.polygon([(70, 126), (82, 106), (70, 118)], fill=(116, 218, 86))
    # Trophy icon
    d.polygon([(118, 128), (154, 128), (146, 158), (126, 158)], fill=(248, 202, 58), outline=(156, 108, 22))
    d.rectangle([131, 158, 141, 174], fill=(248, 202, 58))
    d.rectangle([120, 172, 152, 182], fill=(186, 126, 32))
    for ly in (206, 218, 230, 240):
        d.line([(20, ly), (w - 20, ly)], fill=(108, 98, 84), width=3)
    save_png(img, "news_cover_2.png", colors=48)


def gen_sign_patrol_map():
    """Framed Love Plaza patrol map for Police Station left wall."""
    w, h = 256, 192
    img = Image.new("RGB", (w, h), (236, 222, 184))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, w - 6, h - 6], radius=10, fill=(246, 234, 198), outline=(142, 98, 48), width=5)
    # Header
    d.rectangle([18, 14, w - 18, 42], fill=(56, 104, 168))
    draw_centered_text(d, w // 2, 28, "爱心广场巡逻图", get_font(19), (255, 244, 202))
    # Green park backdrop + beige plaza center
    d.rectangle([18, 48, w - 18, h - 18], fill=(142, 204, 118), outline=(112, 142, 92), width=2)
    d.rounded_rectangle([28, 82, w - 38, h - 26], radius=18, fill=(238, 220, 184), outline=(182, 162, 128), width=2)
    # River band on right
    d.polygon([(w - 42, 48), (w - 18, 48), (w - 18, h - 18), (w - 34, h - 18)], fill=(92, 182, 238))
    # Mini building roof icons across top arc
    roofs = [
        (36, 66, (62, 138, 218)), (74, 58, (72, 152, 226)), (112, 62, (226, 156, 62)),
        (148, 60, (214, 72, 54)), (188, 66, (54, 174, 78)),
    ]
    for rx, ry, col in roofs:
        d.rounded_rectangle([rx - 12, ry - 8, rx + 12, ry + 10], radius=4, fill=col, outline=(72, 58, 44), width=2)
    # Wishing pool circle bottom-left & medallion center
    d.ellipse([42, 124, 84, 158], fill=(72, 178, 238), outline=(228, 226, 218), width=3)
    d.ellipse([110, 112, 146, 148], fill=(244, 204, 92), outline=(92, 168, 228), width=3)
    # Red dashed patrol route loop + pushpins
    pts = [(40, 86), (82, 92), (128, 102), (182, 96), (170, 144), (96, 146), (48, 112), (40, 86)]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(224, 54, 62), width=3)
    for px, py in ((40, 86), (182, 96), (64, 140)):
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(238, 48, 56), outline=(255, 255, 255), width=1)
    save_png(img, "sign_patrol_map.png", colors=48)


def gen_guide_rug():
    """Cozy colorful circular braided woven rug under Guide House mushroom stools."""
    w, h = 320, 320
    cx, cy = w // 2, h // 2
    img = Image.new("RGB", (w, h), (242, 222, 178))
    d = ImageDraw.Draw(img)
    rings = [
        (156, (242, 128, 176), (196, 86, 134)),
        (134, (252, 228, 136), (214, 178, 76)),
        (110, (112, 198, 242), (68, 148, 198)),
        (86, (250, 242, 218), (206, 188, 152)),
        (62, (162, 222, 148), (108, 174, 96)),
        (38, (252, 186, 112), (214, 136, 62)),
    ]
    for r, fill, edge in rings:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=edge, width=4)
        # Subtle braided stitch ticks around ring
        n_st = max(12, int(r * 0.4))
        for i in range(n_st):
            a = i * math.tau / n_st
            r0, r1 = r - 10, r - 3
            d.line(
                [(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                fill=edge, width=2,
            )
    # Center flower motif
    for i in range(6):
        a = i * math.tau / 6.0
        px, py = cx + math.cos(a) * 16, cy + math.sin(a) * 16
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(255, 250, 236))
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(252, 206, 62))
    save_png(img, "guide_rug.png", colors=48)


def gen_stroller_canopy():
    """Cute pastel sky-blue & cream striped sun-canopy texture with pink scalloped edge."""
    w, h = 256, 128
    img = Image.new("RGB", (w, h), (250, 246, 236))
    d = ImageDraw.Draw(img)
    stripe_w = 32
    for i in range(w // stripe_w + 1):
        col = (102, 186, 242) if i % 2 == 0 else (252, 248, 238)
        d.rectangle([i * stripe_w, 0, (i + 1) * stripe_w, h - 18], fill=col)
    # Pink scalloped lace trim along bottom edge
    d.rectangle([0, h - 18, w, h], fill=(246, 142, 188))
    for i in range(16):
        cx = i * 16 + 8
        d.ellipse([cx - 8, h - 22, cx + 8, h - 6], fill=(252, 204, 224), outline=(224, 96, 148), width=2)
    save_png(img, "stroller_canopy.png", colors=32)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    gen_cobble_plaza()
    gen_wood_planks_police()
    gen_wood_planks_press()
    gen_wood_planks_guide()
    gen_church_tiles()
    gen_church_carpet()
    gen_stained_glass_center()
    gen_stained_glass_side()
    gen_sign_rescue()
    gen_sign_bank()
    gen_sign_police_crest()
    gen_sign_new_report()
    gen_sign_moly()
    gen_sign_police_board()
    gen_sign_police_portrait()
    gen_sign_police_emblem()
    gen_sign_mole_reporter()
    gen_sign_archive_drawers()
    gen_sign_mushroom_board()
    gen_sign_medal_exchange()
    gen_mats_and_nameplates()
    # Stylized cartoon architectural textures
    gen_roof_shingles("roof_shingles_blue.png", (62, 138, 218), (118, 192, 248), (38, 92, 162), (28, 66, 124))
    gen_roof_shingles("roof_shingles_red.png", (212, 74, 54), (246, 132, 92), (162, 46, 36), (116, 32, 26))
    gen_roof_shingles("roof_shingles_green.png", (52, 174, 78), (112, 218, 114), (34, 128, 56), (24, 92, 40))
    gen_wall_stone_blocks()
    gen_tower_lancet_glass()
    gen_win_police_mountain()
    gen_sign_press_growth()
    gen_church_lamu_medallion()
    gen_sign_police_cert()
    gen_mush_spots_orange()
    gen_sign_guide_podium()
    # v3 depth & storytelling textures
    gen_plaza_medallion()
    gen_news_frontpage()
    gen_news_cover_2()
    gen_sign_patrol_map()
    gen_guide_rug()
    gen_stroller_canopy()
    total = sum(os.path.getsize(os.path.join(OUT_DIR, f)) for f in os.listdir(OUT_DIR) if f.endswith(".png"))
    print(f"Generated {len(os.listdir(OUT_DIR))} textures in {OUT_DIR}, total = {total / 1024:.1f} KB")


if __name__ == "__main__":
    main()

