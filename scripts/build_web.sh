#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/antigravity/mole_love_church"

# 1. Pack Blender GLBs -> XHS-safe base64 JSON models
python3 "$ROOT/scripts/pack_models.py"

# 2. Bundle Three.js game to ES2017 / Chrome 61 classic IIFE script
"$ROOT/web/node_modules/.bin/esbuild" "$ROOT/web/src/main.js" \
  --bundle --format=iife --target=chrome61,es2017 --minify \
  --outfile="$ROOT/dist/app.js"

# Strip harmless Three.js deprecation console.warn discourse URL so strict URL scanners see zero external links
python3 -c '
p = "'"$ROOT"'/dist/app.js"
s = open(p, "r", encoding="utf-8").read()
s = s.replace("https://discourse.threejs.org/t/updates-to-lighting-in-three-js-r155/53733.", "threejs-r155-lighting")
open(p, "w", encoding="utf-8").write(s)
'

# 3. Package Xiaohongshu Mini-Tool ZIP strictly from dist/ contents (index.html at ZIP root)
rm -f "$ROOT/mole_love_church_xhs_minitool.zip"
(cd "$ROOT/dist" && zip -r -q "$ROOT/mole_love_church_xhs_minitool.zip" . -x '.DS_Store' '*/.DS_Store')

# 4. Run automated compliance audit
python3 "$ROOT/scripts/verify_xhs_zip.py" "$ROOT/mole_love_church_xhs_minitool.zip"
