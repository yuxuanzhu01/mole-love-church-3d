#!/usr/bin/env python3
"""Pack Blender-exported .glb files into XHS-whitelisted .json base64 wrappers.

Xiaohongshu Mini-Tool ZIPs only allow:
  .html .css .js .json .png .jpg .jpeg .gif .webp .svg .mp3 .m4a .aac .wav .mp4 .woff .woff2
Wrapping .glb binaries as JSON base64 payloads under dist/assets/models/*.json keeps
zero .glb files in the ZIP, zero WASM, and zero external CDN fetches.
"""
import base64
import json
import os
import sys

EXPORTS_DIR = "/home/antigravity/mole_love_church/exports"
OUT_DIR = "/home/antigravity/mole_love_church/dist/assets/models"
MODELS = ["plaza", "characters"]
STALE_MODELS = ["church_interior", "police_interior", "press_interior", "guide_interior"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for stale in STALE_MODELS:
        sp = os.path.join(OUT_DIR, f"{stale}.json")
        if os.path.exists(sp):
            os.remove(sp)
            print(f"Removed stale {stale}.json")
    total_raw = 0
    total_json = 0
    for name in MODELS:
        glb_path = os.path.join(EXPORTS_DIR, f"{name}.glb")
        if not os.path.exists(glb_path):
            print(f"MISSING: {glb_path}", file=sys.stderr)
            sys.exit(1)
        with open(glb_path, "rb") as f:
            raw = f.read()
        b64 = base64.b64encode(raw).decode("ascii")
        payload = {
            "format": "glb-b64",
            "name": name,
            "byteLength": len(raw),
            "data": b64,
        }
        out_path = os.path.join(OUT_DIR, f"{name}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, separators=(",", ":"))
        sz = os.path.getsize(out_path)
        total_raw += len(raw)
        total_json += sz
        print(f"Packed {name}.glb ({len(raw)/1024:.1f} KB) -> {name}.json ({sz/1024:.1f} KB)")
    print(f"TOTAL raw GLB: {total_raw/1024:.1f} KB ({total_raw/(1024*1024):.2f} MiB)")
    print(f"TOTAL JSON:    {total_json/1024:.1f} KB ({total_json/(1024*1024):.2f} MiB)")


if __name__ == "__main__":
    main()
