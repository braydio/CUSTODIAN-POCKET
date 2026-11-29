# CUSTODIAN ART-S05 — Dominion Architecture & Logistics v1

Real editable hard-surface GLBs, not concept images. Dark faceted gunmetal, obsidian, crimson practical emitters and a pale three-blade faction motif distinguish this faction from olive military and ivory/orange civilian structures. Procedural geometry with embedded PBR materials; no UV weathering textures, animation clips or damage simulation. Named components are editable. No gameplay changes.

## Manifest and gameplay mapping

| Key | Asset | Ground reservation | Status |
|---|---|---|---|
| relay | S05-001 Military Relay | 1x1 | Existing nonblocking relay; 24x24 historical sprite, retain pad semantics |
| stronghold | S05-002 Dominion Stronghold | 2x2 | Future larger installation concept, not a separate existing entity |
| nexus | S05-003 Supply Processing Nexus | 2x2 | Future standalone supply infrastructure; existing hold supply is not a separate building |
| camp | S05-004 Dominion Forward Camp | 2x2 | Future staging installation, not a separate existing entity |
| carrier | S05-005 Dominion Supply Carrier | 1 tile; 0.8125-unit hull width | Existing mobile carrier, 13px historical art width |
| relay-wreck | S05-006A Destroyed Relay | 1x1 | Future destruction visual; does not imply persistent loot or recovery |
| carrier-wreck | S05-006B Carrier Wreck | 1 tile; 0.8125-unit width | Existing recoverable carrier wreck; art candidate |

The four installations have identical powered/unpowered geometry. Carrier has a single active master; wrecks have no power-state variant. The powered labels are art states, not assertions about electrical mechanics of the Dominion. Front +Z, Y up, origin at ground center. Footprints for future buildings are provisional. Existing relay is walkable in the game; larger art does not change its collision, and may require depth/occlusion treatment. Do not use a larger 2x2 prototype as a replacement without gameplay agreement.

## Scene Composer v2.2 RC1 capture

Extract into your existing project root; retain the ART-S05 directory. Reuse your working backend. Run in ART-S05:

```bash
python3 capture.py preflight --prefix ART-S05 --out evidence/preflight-local
python3 capture.py review --prefix ART-S05 --out evidence/review-local
python3 capture.py clay --prefix ART-S05 --out evidence/clay-local
python3 capture.py depth --prefix ART-S05 --out evidence/depth-local
```

Omit `--prefix ART-S05` if the backend root is the kit itself; default port 8766. `--asset relay` (or another manifest key) restricts the batch. The client submits serial jobs, preserves revision, bounds, hashes, logs, and results. Do not change assets during captures. On timeout check the existing server job before resubmitting. `review-series-comparison.json` shows the seven objects at a shared scale, omitting local lights; separate relay camera comparison scenes are provided. All 30 manifests validated via the actual v2.2 backend. 14 production preflight scenes passed. No Blender renderer available in the authoring environment; real Cycles captures are pending.

After visual approval:

```bash
python3 capture.py production --prefix ART-S05 --out evidence/production-local
```

Review: 1200 square, 32 samples; production: 512 square, 128 samples, transparent, ground off; orthographic 65 degrees elevation, yaw zero, span 4 units. Four-unit span gives 128 source px/unit; 16 native px/unit after 8:1 downsampling. Global lights same as S03, low red local light only on powered installations. The carrier has four fixed-camera production directions: active (+Z/south), east (+X), north (-Z), west (-X). Do not use auto-framed directional export. The wreck is one static orientation. `capture-index.json` enumerates 11 review + 14 production jobs; five supplemental scenes bring the total to 30. Review and diagnostics skip the three additional carrier directions.

Example sprite prep (output folder must exist):

```bash
mkdir -p sprites
python3 tools/prepare_sprite.py evidence/production-local/prod-relay-powered/render.png sprites/relay.png --tiles 1
python3 tools/prepare_sprite.py evidence/production-local/prod-carrier-active/render.png sprites/carrier.png --tiles 1 --width-units 0.8125
```

64x64 RGBA candidate, proposed pivot (32,36). Existing relay 24x24 and carrier roughly 13x13 native art need anchored crop/packing and palette conversion before actual integration. Do not treat the 64px canvas as gameplay collision. Ship ground shadows/health bars as separate runtime layers, not baked. Wreck asset does not implement salvage. No independent radar, reactor or track animations authored yet.

## Operator staging and occlusion

`lab/native/operator-lineup.png`: actual packed RC32 Operator sprites at unmodified game density plus locally rendered models; seven static four-position sheets, eight animated GIFs for four installations (slow review and gameplay speed). These are native-size offline mockups, not Blender or mGBA tests. Clearance routes are conservative square reservations, not actual collision; relay is nonblocking in the game. No physical-human-scale requirement: compressed GBA proportions intentional. Local VTK renders are geometry/color references, not Cycles material/emission tests. All seven objects can be registered in a fresh ART-LAB-01 fork:

```bash
python3 lab/install_lab_assets.py /path/to/ART-LAB-01 /path/to/ART-LAB-01-S05
cd /path/to/ART-LAB-01-S05
# Only if operator-calibration.json is absent:
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python tools/prepare_operator.py -- --root "$PWD"
python3 tools/build_stage.py --asset all --static-only
python3 tools/capture_lab.py static --asset s05-relay --prefix ART-LAB-01-S05 --out evidence/s05-relay
```
Use a fresh fork for loops, `build_stage.py --asset s05-relay --speed 2`; `capture_lab.py loop --asset s05-relay --prefix ART-LAB-01-S05 --out evidence/s05-loop`. The existing lab must already have working Operator conversion for true 3D staging. S05 installer tested against supplied original lab ZIP; actual posed character captures are pending. For carrier use static comparison; a route around a stationary vehicle is a clearance demonstration only.

## Rebuild & validation

Python numpy, scipy, trimesh; optional VTK and Pillow for geometry previews. From kit: `python source/generate_s05.py --preview`, `python tools/build_scenes.py`. Native mockups: `python tools/native_preview.py /path/to/CUSTODIAN-GBA-v1.0.0-rc32-source.zip`. With local service available: `python tools/validate.py --prefix ART-S05`. Evidence/manifest files preserve source and asset hashes; no native sprite integration or final acceptance claimed. The original concept is an art direction, not exact geometry. Source package contains editable individual mesh nodes, not photorealistic textures.
