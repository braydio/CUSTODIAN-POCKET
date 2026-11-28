# CUSTODIAN ART-S02 — Military Architecture v1

Three editable military structure masters continuing ART-S01 v2. Six GLBs (powered/unpowered), 17 Scene Composer v2.2 RC1 presets, batch client, generator, candidate sprite exporter, local previews and validation. No game code or original ART-S01 files changed. Model names and geometry follow the RC32 construction contract; visual review and GBA integration are pending.

| Asset | Footprint | Integrity | Power | Distinguishing features |
|---|---|---|---|---|
| S02-001 Barracks | 2×2 | 10 HP | 2 W | Twin armored quarters, unit dispatch door, roof identification, warm entrance lamp |
| S02-002 Observation Tower | 1×1 | 8 HP | 2 W | Tall braced support, sensor cabin, cyan radar array, amber beacon |
| S02-003 Bunker | 1×1 | 15 HP | 4 W | Low concrete casemate, armored twin-barrel turret, sensor and hardened firing recess |

GLB coordinates +Y up, +Z front, ground centered at origin. 1 logical unit = 1 tile. Embedded PBR materials, named mesh nodes, no external textures. Geometry is identical between powered/unpowered; emission is disabled in the latter. Radar/turret parts named MOVING_* are editable but not rigged or animated. Doors and recesses are visual only, not new traversal gameplay. Local previews use VTK approximations rather than Cycles and do not reproduce the service lighting or material shading exactly.

## 1. Capture using your existing Scene Composer v2.2 backend
Extract the entire kit into a new ART-S02 directory. Keep assets/ next to the scene JSONs. Set the backend project root to the extracted kit, or use a common parent and pass --prefix ART-S02 to the client. Do not overwrite ART-S01. If you need to restart your backend, from its installation directory use:

```bash
export SCENE_COMPOSER_PROJECT_ROOT=/absolute/path/to/ART-S02
python3 backend.py --port 8766
```

In a separate terminal from the extracted kit:

```bash
python3 capture.py preflight --out evidence/preflight
python3 capture.py review --out evidence/review
python3 capture.py clay --out evidence/clay
python3 capture.py depth --out evidence/depth
```

Use fresh output folders each time. Review sends six powered/unpowered scenes at 1200px, Cycles 32 samples; clay/depth sends three powered diagnostic scenes. Open review-series-comparison.json for a common scale lineup; global lights only in that scene. Individual review scenes include local lights. Additional barracks camera variants (55°/0°, 65°/15°, 75°/0°) and no-local-light preset are supplied for comparison. Keep the shared ART-S01 camera unless the calibration review requires changing BOTH batches. Include the approved Operator in a copy of a scene at authoritative scale; do not auto-fit individual models. Capture PNG and scene JSON, retain job logs and hashes. The batch client is adapted from the working S01 client; its S02 preflight has been checked against the local backend. Actual Blender capture requires your desktop.

## 2. Production captures (after visual approval)

```bash
python3 capture.py production --out evidence/production
mkdir -p sprites
python3 tools/prepare_sprite.py evidence/production/prod-barracks-powered/render.png sprites/barracks-powered.png --tiles 2
python3 tools/prepare_sprite.py evidence/production/prod-tower-powered/render.png sprites/tower-powered.png --tiles 1
python3 tools/prepare_sprite.py evidence/production/prod-bunker-powered/render.png sprites/bunker-powered.png --tiles 1
```

Repeat the sprite preparation for unpowered images. Orthographic 65° elevation, yaw 0°, fov 4 (square four-unit span), 512×512 transparent RGBA, no ground, 128 Cycles samples. Same framing and ground pivot as ART-S01: nominal (32,36) on 64×64 candidate canvas. One tile =128 source px =16 native px. Two tiles =256 source px =32 native px. Do not crop, normalize, or independently center. Actual ground anchor still requires an approved calibration capture. Conservative static projected bounds are not rendered alpha bounds. Use the existing Scene Composer passes depth, normal, emission and object-mask if needed (fork scene first); don't use auto directional framing. No dedicated shadow-catcher pass. Geometry grouping for independently rendered upper layers and moving parts is future work. Sprite tool checks alpha, clipping and width; no quantization or native packing. Tower upper artwork will require explicit depth/occlusion validation; 1×1 collision remains authoritative. Bunker turret art is static for now, not a simulated directional weapon state.

## 3. Review checklist

- Barracks: roof and dispatch entry read at 32px width; distinct from warehouse.
- Tower: radar/antenna silhouette at 16px width; no false walkable gaps; top artwork can overlap nearby tiles without enlarging collision.
- Bunker: low silhouette and turret readable at 16px width; no enterable interior implied.
- All: same scale, camera, lighting, ground origin as S01; powered/unpowered alignment; alpha background; no baked sparks, exhaust or bloom.
- Return review PNGs and scene JSONs, preferably ZIP of evidence/review. Then approve or iterate before native sprite packing.

## 4. Rebuild

Python dependencies: numpy, scipy, trimesh; optional VTK and Pillow for previews. From kit root: `python source/generate_s02.py --preview` then `python tools/build_scenes.py`. The shared S01 v1/v2 generator modules supply the geometry and materials. Run `capture.py preflight` to validate scenes. `model-validation.json` records the actual exported GLB hashes, geometry and bounds. `scene-validation.json` records service static analysis. Model validation compares geometry and transforms between power states. Exact binary reproduction across different library versions is not promised. The kit is a capture candidate, not native runtime art.
