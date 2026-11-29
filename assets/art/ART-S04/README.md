# ART-S04 — Transportation Infrastructure v1.1 (corrected)
Replaces v1: corrected glTF Y-up/+Z front export, fixed two overhanging components, restored fixed 65-degree cardinal camera and four-unit span, serial capture client, native-scale Operator mockups and lab registration. No gameplay changes. All footprints provisional for gameplay owner.

| Key | Asset | Footprint |
|---|---|---|
| terminal | Logistics Terminal | 2x2 |
| warehouse | Regional Warehouse | 2x2 |
| cargo | Cargo Loading Station | 2x2 |
| dispatch | Courier Dispatch Hub | 1x1 |

## Capture
Extract the ART-S04 directory in your Scene Composer project root. From inside ART-S04, run against your existing local v2.2 service (omit prefix if root is ART-S04):

```bash
python3 capture.py preflight --prefix ART-S04 --out evidence/preflight-local
python3 capture.py review --prefix ART-S04 --out evidence/review-local
python3 capture.py clay --prefix ART-S04 --out evidence/clay-local
python3 capture.py depth --prefix ART-S04 --out evidence/depth-local
```
Use --asset terminal, warehouse, cargo or dispatch for one structure. Open review-series-comparison.json for the lineup. After approval run capture.py production with a fresh output directory. Review 1200x1200, 32 samples; production 512x512 RGBA, 128 samples, ground off. Fixed orthographic camera, span 4, elevation 65 degrees, yaw 0. No runtime approval implied. Local geometry previews differ from Cycles and concept references; procedural models are simplified interpretations.

## Operator staging
lab/native contains actual RC32 sprite mockups using local model renders, not native runtime or genuine 3D Operator captures. Install into a fresh lab fork:
```bash
python3 lab/install_lab_assets.py /path/to/ART-LAB-01 /path/to/ART-LAB-01-S04
```
Individual keys s04-terminal, s04-warehouse, s04-cargo, s04-dispatch avoid overwriting existing warehouse. Use original lab README for pose preparation and capture; actual Blender staging remains pending.

## Rebuild
Python numpy/trimesh/scipy/VTK/Pillow: python source/generate_s04.py; python tools/build_scenes.py. Native mockups additionally require exact RC32 source ZIP: python tools/native_preview.py /path/to/rc32-source.zip. Local preflight passed on actual Scene Composer v2.2 RC1 backend for eight scenes. Real Cycles renders, runtime occlusion and sprite packing remain pending. Exact binaries included here.
