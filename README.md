# Mole's World 3D: Love Church Plaza

<p align="center">
  <img src="./dist/assets/ui/mole_head_avatar.png" alt="Mole's World 3D Logo" width="110" />
</p>

<p align="center">
  <strong>Playable 3D Open-World Recreation of Classic 2D Mole's World (摩尔庄园) Love Church Plaza</strong><br/>
  Built procedurally with <strong>Blender 4 Python API</strong> + <strong>Three.js</strong> — playable directly in desktop & mobile browsers via GitHub Pages.
</p>

<p align="center">
  <a href="https://yuxuanzhu01.github.io/mole-love-church-3d/"><strong>▶ Play Live on GitHub Pages</strong></a>
</p>

---

## Highlights

- **Seamless Walk-In Open World** — All four landmark interiors (**Love Church**, **SMC Police Station**, **Mole Times Press 2F**, and **Love Guide House**) are built directly inside a unified 3D plaza (`plaza.glb`). Walk up to any doorway and hinged doors swing open automatically with sound effects, cutaway roofs reveal the furnished interior, and transparent double-sided windows let you see out to the plaza and in from the street.
- **Physical Lighting, 4 Times of Day & Weather** — Switch smoothly between **Morning**, **Day**, **Sunset**, and **Night** plus **Sunny** and **Rainy** weather right from the top HUD bar. Features `RoomEnvironment` PMREM reflections, adaptive soft shadows, sunset/night glowing lanterns, soft bokeh fireflies, 3D slanted raindrops (automatically culled indoors), puddle splash rings, and physically reflective wet cobblestones.
- **Interactive Swaying Grass & Flowing Stream Bridge** — ~1,100 instanced wind-animated grass tufts bend around both your Mole and your hopping Lamu companion. Walk across the east wooden arch bridge over custom GLSL flowing stream water and the animated wishing pool fountain.
- **Authentic 2D Scene BGM + Spatial Ambience & Foley** — Crossfades original classic 2D Mole's World scene tracks (`BGM_001g`, `FX_002`, `BGM_009`, `BGM_002`) as you cross thresholds, layered with distance-reactive flowing water, birdsong, night crickets, indoor-muffled rain, surface-aware footsteps (stone / wood / grass / rain splashes), door creaks, and prop SFX.
- **22 Clickable Prop Interactions** — Click or tap scene objects (Church Bell, Mailbox, Giant Pumpkin, Fountain, Stream, Streetlamps, Chandelier, Altar Chest, Police Lamp & Trophy, Press Typewriter & Paper Stack, Lamu Plush, Stroller, Benches, etc.) for custom animations, particle bursts, and sound effects.
- **7 Classic & Casual Outfits + Companion Lamu** — Dress your sky-blue Mole in 7 outfits (Denim Overalls, Student Set #183, Molele Adventure Vest, Summer Picnic #334, Yellow Duck Raincoat, Strawberry Hoodie, and Classic Navy Sailor) while your cherry-red Lamu hops behind you with independent world-space spring physics.
- **Quests, 6-Stamp Passport & Postcard Studio** — Complete Officer Ai'er's SMC patrol quest with Reporter Amy, toss custom wishing bottles into the Wishing Pool, collect all 6 landmark stamps, and generate downloadable postcards or *Mole Times* front-page extras.

---

## Screenshots

| Seamless Open-World Plaza (Day) | Walk-In Church Sanctuary |
| :---: | :---: |
| ![Plaza Day](./docs/images/v4_live_plaza_day.png) | ![Church Interior](./docs/images/v4_live_church_inside.png) |

| Looking Out Through Clear Press Windows | Wooden Arch Bridge & Flowing Stream |
| :---: | :---: |
| ![Window Lookout](./docs/images/v4_live_window_lookout.png) | ![Bridge & Sailor](./docs/images/v4_live_bridge_sailor.png) |

| Golden Sunset | Starry Night & Fireflies |
| :---: | :---: |
| ![Sunset](./docs/images/v4_live_sunset.png) | ![Night](./docs/images/v4_live_night.png) |

| Rainy Weather & Duck Raincoat | Mobile Portrait Layout (390×844) |
| :---: | :---: |
| ![Rainy Weather](./docs/images/v4_live_rain_raincoat.png) | ![Mobile UI](./docs/images/v4_live_mobile.png) |

---

## Controls

| Platform | Action | Input |
|---|---|---|
| **Desktop** | Move | `W A S D` or Arrow Keys |
| **Desktop** | Orbit Camera / Zoom | Drag Mouse / Scroll Wheel |
| **Desktop** | Jump / Talk & Interact | `Space` / `E` or `Enter` |
| **Desktop** | Interactive Props | Click directly on objects in the 3D scene |
| **Mobile** | Move / Orbit / Interact | Left Virtual Joystick / Drag Right Side / Tap Props & Action Buttons |

---

## Project Structure

```text
mole-love-church-3d/
├── blender/
│   ├── scripts/              # Procedural Blender 4 Python builders (plaza, characters, textures)
│   └── textures/             # Generated signage, stained glass, and floor/wall textures
├── exports/
│   ├── plaza.glb             # Unified seamless plaza + 4 furnished interiors + bridge
│   └── characters.glb        # Sky-blue player Mole (7 outfits), Lamu, and 5 NPCs
├── shared/
│   └── scene_layout.json     # Shared coordinates, zones, doors, colliders, NPCs & interactables
├── web/
│   ├── package.json          # Three.js & esbuild dependencies
│   └── src/
│       ├── main.js           # Game bootstrap, HUD wiring, quest/wardrobe/audio loop
│       ├── world.js          # Three.js engine, GLSL water/grass shaders, weather, ToD & props
│       ├── controls.js       # GTA-style follow camera, interior wall-clip, tap raycast & joystick
│       ├── audio.js          # Authentic 2D MP3 BGM crossfade + Web Audio spatial ambience/foley
│       ├── gameData.js       # Outfits, elevation math, zone detection, dialogues & stamps
│       ├── ui.js             # Classic parchment HUD, wardrobe, passport, dialogue & modals
│       ├── modelLoader.js    # Offline GLB-base64 JSON & gzip loader
│       ├── postcard.js       # Postcard & Mole Times front-page canvas composer
│       └── xhsBridge.js      # Xiaohongshu Mini-Tool / browser bridge & storage fallback
├── scripts/
│   ├── pack_models.py        # Packs .glb binaries into whitelisted base64 JSON bundles
│   ├── build_web.sh          # Bundles ES2017 IIFE via esbuild + builds & audits Mini-Tool ZIP
│   ├── build_standalone_html.py  # Builds zero-server single-file standalone HTML
│   └── verify_xhs_zip.py     # Automated compliance verifier (size, extensions, CSP, zero eval)
├── dist/                     # Ready-to-serve web build (deployed to GitHub Pages)
└── docs/images/              # Showcase screenshots
```

---

## Local Development & Building

### Prerequisites
- **Node.js** 18+ (for `esbuild` & `three`)
- **Python 3.10+** (for model packing & standalone HTML packaging)
- *(Optional)* **Blender 4.0+** (only if regenerating 3D `.glb` assets from `blender/scripts/`)

### Build & Run Locally

```bash
# 1. Install web dependencies
cd web && npm install && cd ..

# 2. Pack GLB models, bundle app.js, and verify dist/
bash scripts/build_web.sh

# 3. Serve dist/ locally with full WebGL2 GPU acceleration
python3 -m http.server 8000 --directory dist
# Open http://localhost:8000 in Chrome, Edge, or Safari
```

### Regenerating 3D Assets in Blender (Optional)

```bash
blender --background --python blender/scripts/generate_textures.py
blender --background --python blender/scripts/build_characters.py
blender --background --python blender/scripts/build_plaza.py
```

---

## License & Attribution

This is an unofficial non-commercial fan recreation created for educational and nostalgic appreciation of classic **Mole's World (摩尔庄园)**. All original IP, character designs, and classic scene music belong to their respective copyright holders.
