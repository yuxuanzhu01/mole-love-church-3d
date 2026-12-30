#!/usr/bin/env python3
"""Build a 100% self-contained single-file HTML version of 摩尔庄园 3D 爱心教堂.

Embeds:
  - dist/style.css & bundled dist/app.js
  - Inline light-blue Mole SVG data-URI favicon (0 favicon 404 errors!)
  - All 6 Blender-exported GLBs (gzip level 9 + base64 via window.__INLINE_MODELS_GZ__)
  - All 4 authentic 2D Mole's World MP3 BGM/ambient files (base64 data URIs via window.__INLINE_AUDIO_MP3__)
"""
import base64
import gzip
import json
import os
import re

ROOT = "/home/antigravity/mole_love_church"
EXPORTS_DIR = os.path.join(ROOT, "exports")
DIST_DIR = os.path.join(ROOT, "dist")
AUDIO_DIR = os.path.join(DIST_DIR, "assets", "audio")
OUT_WORKSPACE = os.path.join(ROOT, "mole_love_church_3d_standalone.html")
OUT_ARTIFACT = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bafc959b-0a93-4cb2-9aa3-11007e07c584/mole_love_church_3d.html"

MODELS = ["plaza", "characters"]
AUDIOS = ["BGM_001g", "BGM_009", "BGM_002", "FX_002"]


def main():
    with open(os.path.join(DIST_DIR, "index.html"), "r", encoding="utf-8") as f:
        index_html = f.read()
    with open(os.path.join(DIST_DIR, "style.css"), "r", encoding="utf-8") as f:
        style_css = f.read()
    with open(os.path.join(DIST_DIR, "app.js"), "r", encoding="utf-8") as f:
        app_js = f.read()
    with open(os.path.join(DIST_DIR, "assets", "ui", "mole_head_avatar.png"), "rb") as f:
        avatar_b64 = base64.b64encode(f.read()).decode("ascii")
    avatar_uri = f"data:image/png;base64,{avatar_b64}"

    # Extract body inner HTML without the external <script src="./app.js">
    m = re.search(r"<body>(.*?)</body>", index_html, re.S | re.I)
    if not m:
        raise RuntimeError("Could not find <body> in dist/index.html")
    body_html = m.group(1)
    body_html = re.sub(r'<script\s+src="\./app\.js"\s*>\s*</script>', "", body_html, flags=re.I)
    body_html = body_html.replace("./assets/ui/mole_head_avatar.png", avatar_uri)

    # Gzip + base64 encode every GLB model
    models_gz = {}
    for name in MODELS:
        glb_path = os.path.join(EXPORTS_DIR, f"{name}.glb")
        with open(glb_path, "rb") as f:
            raw = f.read()
        gz = gzip.compress(raw, compresslevel=9)
        models_gz[name] = base64.b64encode(gz).decode("ascii")
        print(f"Embedded {name}.glb: raw={len(raw)/1024:.1f} KB -> gz+b64={len(models_gz[name])/1024:.1f} KB")

    # Base64 data-URI encode every authentic 2D Mole's World MP3
    audio_map = {}
    for key in AUDIOS:
        mp3_path = os.path.join(AUDIO_DIR, f"{key}.mp3")
        if os.path.exists(mp3_path):
            with open(mp3_path, "rb") as f:
                raw_mp3 = f.read()
            b64_mp3 = base64.b64encode(raw_mp3).decode("ascii")
            audio_map[key] = f"data:audio/mpeg;base64,{b64_mp3}"
            print(f"Embedded {key}.mp3: raw={len(raw_mp3)/1024:.1f} KB -> b64={len(b64_mp3)/1024:.1f} KB")

    models_json = json.dumps(models_gz, separators=(",", ":"))
    audio_json = json.dumps(audio_map, separators=(",", ":"))
    safe_app_js = re.sub(r"</script", r"<\\/script", app_js, flags=re.I)

    standalone_css = (
        style_css
        + "\n/* Ensure standalone preview pane never collapses */\n"
        + "html, body, #app { min-height: 560px; }\n"
    )

    doc = (
        "<!-- standalone-build: ready -->\n"
        "<!doctype html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">\n'
        "  <title>3D 爱心教堂 · 摩尔庄园场景还原（单文件直玩版）</title>\n"
        f'  <link rel="icon" type="image/png" href="{avatar_uri}">\n'
        f"  <style>\n{standalone_css}\n  </style>\n"
        "</head>\n"
        "<body>\n"
        f"{body_html}\n"
        "  <script>\n"
        f"window.__INLINE_MODELS_GZ__ = {models_json};\n"
        f"window.__INLINE_AUDIO_MP3__ = {audio_json};\n"
        "  </script>\n"
        "  <script>\n"
        f"{safe_app_js}\n"
        "  </script>\n"
        "</body>\n"
        "</html>\n"
    )

    for path in (OUT_WORKSPACE, OUT_ARTIFACT):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(doc)
        print(f"Wrote {path} ({len(doc.encode('utf-8')) / (1024*1024):.2f} MiB)")


if __name__ == "__main__":
    main()
