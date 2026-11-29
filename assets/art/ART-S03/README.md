# ART-S03 — Civilian Industry & Power v1

CUSTODIAN: Outpost GBA artwork track. Four editable 3D masters, with matching powered and unpowered GLBs, 21 Scene Composer v2.2 scene presets, actual RC32 Operator native-scale mockups, and a non-overwriting ART-LAB-01 registration utility. No gameplay changes. Footprints are provisional art assumptions, not current gameplay implementation contracts.

| Key | ID | Footprint | Visual identity |
|---|---|---|---|
| refinery | S03-001 | 2x2 | Ivory tanks, copper vapor pipes, teal liquid manifold, blue pump |
| manufacturing | S03-002 | 2x2 | Open blue steel shed, orange hydraulic press, feed rollers |
| power | S03-003 | 2x2 | Cream turbine, ochre bands, blue alternator, two cooling fans |
| substation | S03-004 | 1x1 | Blue transformer, ceramic insulators, copper busbars |

## Import / capture

Unzip into your existing Scene Composer project's parent directory. Reuse the working v2.2 RC1 service; do not reinstall it. Run from ART-S03. If backend project root is the kit itself, omit `--prefix ART-S03`. Otherwise use the kit's actual path relative to that root. Output directories must not exist.

```bash
python3 capture.py preflight --prefix ART-S03 --out evidence/preflight-local
python3 capture.py review --prefix ART-S03 --out evidence/review-local
python3 capture.py clay --prefix ART-S03 --out evidence/clay-local
python3 capture.py depth --prefix ART-S03 --out evidence/depth-local
```
Use `--asset refinery` (or manufacturing/power/substation) for a single building. Default port 8766. Render jobs are serial, with manifests, revision, asset evidence, logs and output hashes. Do not modify sources while capturing. If a job times out, inspect the server before restarting; the client does not cancel it.

Open `review-series-comparison.json` for a lineup of all four. Review assets individually before approving production. The lineup omits localized lights and uses a larger shared camera span. The other supplemental presets are `review-refinery-55e-0y.json`, `review-refinery-65e-15y.json`, `review-refinery-75e-0y.json`, `review-refinery-65e-no-local.json`.

Review: 1200 square, 32 Cycles samples, orthographic 65 degrees elevation/yaw 0, span 4; ground on. Production: 512 square, 128 samples, same orthographic span/camera and pivot, transparent background, no ground. Global ambient 0.10, sun 2.4; key 420, fill 110, rim 100. Local work lights disabled in unpowered scenes; material geometry identical. Generation code and local previews are included. Local previews use VTK directional lighting, not actual Cycles material or emission evaluation.

## Operator staging

`lab/native/operator-lineup.png` and four `*-positions.png` show actual packed RC32 Operator sprites at native scale alongside locally rendered structure candidates. Eight GIFs (slow review and gameplay-speed) demonstrate proposed rear/front ordering. This is an offline composite, not an actual GBA test or genuine 3D character animation. Architectural proportions are intentionally stylized; do not enlarge structures solely to match physical human dimensions. No production art is approved by these mockups alone.

For real 3D staging, use your original ART-LAB-01 kit and the supplied utility:

```bash
python3 lab/install_lab_assets.py /path/to/ART-LAB-01 /path/to/ART-LAB-01-S03
cd /path/to/ART-LAB-01-S03
# If operator-calibration.json is absent, prepare the character first:
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python tools/prepare_operator.py -- --root "$PWD"
python3 tools/build_stage.py --asset all --static-only
python3 tools/capture_lab.py static --asset lineup-s03 --prefix ART-LAB-01-S03 --out evidence/s03-lineup
```
The new fork copies source and posed assets if present; it does not modify the original lab. Use a separate fresh fork for animated circuits (generator rejects existing lab scenes), then `python3 tools/build_stage.py --asset refinery --speed 2` and `python3 tools/capture_lab.py loop --asset refinery --prefix ART-LAB-01-S03 --out evidence/loop-refinery`. Use the other three keys similarly. Lab v1 uses provisional walking poses for genuine 3D circuits, not the questionable Running.fbx; native mockups use the actual RC32 running sprites. True Blender pose capture, architectural occlusion and native runtime acceptance remain pending.

## Production — only after review

```bash
python3 capture.py production --prefix ART-S03 --out evidence/production-local
mkdir -p sprites
python3 tools/prepare_sprite.py evidence/production-local/prod-refinery-powered/render.png sprites/refinery-powered.png --tiles 2
```
Repeat for both states of each structure, using `--tiles 1` for substation. Output 64x64 RGBA at 16 px/unit, fixed pivot (32,36), candidate only. Preserve the source PNGs and metadata. For the final game renderer, separate shadow/occlusion layers, palette conversion and actual runtime checks belong to integration. No smoke or sparks baked into masters; named moving components are editable but not rigged or animated.

## Rebuild

Python 3, numpy, scipy, trimesh; VTK and Pillow for local previews.

```bash
python3 source/generate_s03.py --preview
python3 tools/build_scenes.py
python3 tools/native_preview.py /path/to/CUSTODIAN-GBA-v1.0.0-rc32-source.zip
```
All model files reload; exact footprint and grounding, matching geometry/faces/transforms, and 21 manifests validated through actual supplied Scene Composer v2.2 backend. Eight isolated production preflights passed over HTTP. Blender unavailable in authoring environment; real captures are pending. No game files changed.
