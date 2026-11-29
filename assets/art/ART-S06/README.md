# ART-S06 — Mobile Units & Dominion Guardian v1

CUSTODIAN: Outpost GBA artwork track. 11 existing RC32 gameplay entities, 13 editable GLB masters (Warden idle/windup/recovery), 71 explicitly directed production captures, 13 isolated beauty review scenes and one shared-scale lineup. No gameplay or runtime code changes. Model geometry and scene manifests are validated locally with supplied Scene Composer v2.2 RC1. Actual Blender/Cycles captures and native palette approval are pending. All assets are procedural hard-surface masters with independent named parts, embedded PBR materials, not skinned or animated rigs. No new gameplay roles are implied.

| Key | Asset | Legacy canvas | Legacy draw anchor | Directions |
|---|---|---|---|---|
| charter | S06-001 Charter Rover | 16x16 | 8,8 | 4 |
| light | S06-002 Light Courier | 16x16 | 8,8 | 4 |
| heavy | S06-003 Heavy Courier | 16x16 | 8,8 | 4 |
| vanguard | S06-004 Vanguard | 24x24 | 12,20 | 8 |
| siege | S06-005 Siege Carrier | 24x24 | 12,20 | 8 |
| sentinel | S06-006 Sentinel | 24x24 | 12,21 | 8 |
| stalker | S06-007 Stalker | 32x32 | 16,24 | 8 |
| bastion | S06-008 Bastion | 40x40 | 20,32 | 8 |
| watcher | S06-009 Watcher | 40x40 | 20,32 | 8 |
| lancer | S06-010 Lancer | 40x40 | 20,32 | 8 |
| warden | S06-011 Warden (three state poses) | 40x40 | 20,34 | anchored, south only |

Ground origin center, GLB +Y up/+Z front. Watcher intentionally floats. Civilian ivory/blue/orange, military olive/gold/cyan, Dominion charcoal and red. Warden recovery core cyan, windup red. Cargo deck intentionally empty: actual cargo, armor and disabled state effects remain separate overlays and are not baked into the masters. Mesh nodes with MOVING_ names identify candidate components, not rig pivots or animation clips. Warden is stationary, not a mobile sixth hostile. Gameplay canvas sizes, anchors, entity mappings and original silhouette bounds are from the available RC32 source archive (hostile_render.h, military_render_rc22.h, ui_rc4.h, game.c and packed art arrays). Latest gameplay branch not inspected; reconcile before integration.

## Scene Composer
Extract kit alongside ART-S05. Keep the existing service. Run commands inside ART-S06, omit `--prefix ART-S06` if the backend project root is the kit itself. Use an unused output directory.

```
python3 capture.py preflight --prefix ART-S06 --out evidence/preflight-local
python3 capture.py review --prefix ART-S06 --out evidence/review-local
python3 capture.py production --asset sentinel --prefix ART-S06 --out evidence/production-sentinel
```
Full production (`--asset all`, default) submits 71 serial renders; first test one unit. `--asset warden` captures all 3 states. `clay` and `depth` work for isolated review scenes. Review scenes are 1200x1200 at 32 samples; production is 512x512 transparent RGBA, ground disabled, 128 samples. Orthographic 65deg elevation, yaw 0, full vertical span 4 units, same pixel density 16 per unit. Object orientation changes instead of camera framing. The main capture camera uses a lower-in-image logical ground pivot (32,48) on the 64px intermediate to accommodate tall units. This is a translation, not a change in projection or density. Per-asset integer visual Y offset aligns the art with the existing legacy anchor and is fixed across headings/states. See capture-index.json. Conservative projected geometry bounds checked for all headings. Legacy art is a stylized projection; some geometry proportions are intentionally vertically exaggerated to maintain screen presence. No gameplay collision changes.

## Native conversion & review
```
python3 tools/prepare_sprite.py evidence/production-sentinel/prod-sentinel-idle-south/render.png sprites/sentinel-south.png --view prod-sentinel-idle-south
```
Pillow required; converts 512x512 RGBA to a fixed 64x64 intermediate, then fixed legacy canvas crop, not fit-to-content. Rejects blank/clipped/opaque output or out-of-bounds alpha; allows one raster pixel tolerance against measured RC32 maximum extents. Use --filter lanczos only for A/B comparison. Unindexed PNG only; run palette QA before integration. `reference/` contains actual RC32 reference sprites, local rendered candidate sprites and 240x160 viewport mockups including the actual Operator. All reference and candidate images retain their pixel dimensions. `previews/native-comparison.jpg` magnifies full viewport images for review, not individual assets. Local VTK renders are not Cycles results. Mobile units need directional movement/combat animations and motion tests, not a building perimeter loop. The existing art pipeline's ART-LAB-01 can stage future interactions; no true 3D Operator animation or runtime verification in this batch.

## Rebuild
`python source/generate_s06.py --preview` (numpy, trimesh, scipy, VTK, Pillow). `python tools/build_scenes.py`. `python tools/review_native.py /path/to/CUSTODIAN-GBA-v1.0.0-rc32-source.zip`. The geometry generator runs without VTK if --preview is omitted. Local preview contact sheet layout may differ on rebuild. Exact GLB binaries are in assets; source and checksums included. No native GBA ROM produced in this art-only batch.
