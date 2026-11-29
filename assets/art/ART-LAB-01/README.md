# CUSTODIAN ART-LAB-01 — Operator architectural calibration kit v1

## Purpose and status
This is a reusable Scene Composer v2.2 RC1 review project generator, not an approved GBA art integration. Contains the exact user-supplied Mixamo65 T-Pose and three animation-only FBXs, six actual ART-S01 v2 / ART-S02 v1 powered GLB masters, a local Blender pose preparation tool, scene/capture generators, and six animated **native 2D** mockups from actual RC32 sprites and S01 production captures. No changes to game or Scene Composer service. The Blender-specific step has not been executed here because Blender is unavailable; the service manifest/route fixtures were tested with substitute geometry only and are not real Operator renders.

## 1. Import and calibrate
Extract the ZIP into a new `ART-LAB-01` folder, under the already working service's project root. In that folder:

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python tools/prepare_operator.py -- --root "$PWD"
```

This imports the T-pose and the supplied Idle/Walking animation FBXs in Blender, checks imported bone names and hierarchy, maps pose rotations through the respective rest axes, transfers hips translation, removes walking horizontal travel along the measured root-motion axis, preserves vertical motion and lateral sway, and exports one evaluated idle and 12 walking pose GLBs to `assets/operator/`. Poses are static GLBs so the existing Scene Composer service need not support timeline playback. Original FBX files are not modified. Output `operator-calibration.json` records actual pose bounds, horizontal radius, source clip ranges, scale, material inventory, and GLB hashes. Inspect skinning, texture presence, facing, vertical grounding and clip seam before accepting. The tool deliberately does not export the suspect Running.fbx as a cycle.

Default scale is a **provisional visual calibration**, using the 65° camera to match the actual RC32 south idle visible height of 30 px at 16 px/tile. It is not a physical height standard, and the source idle pose is not guaranteed to match the original packed pose. Override with `--scale NUMBER` to set logical units per imported Blender unit after review; `--facing-offset DEGREES` corrects source forward direction if necessary. Default Blender export front is -Y (GLB +Z), verify this visually. `--idle-frame`, `--walk-start`, `--walk-end`, `--walking-poses` are adjustable. The walking range is deliberately trimmed to relative frames 0–41 (source terminal frame appears to reset root translation). It is not a certified seamless cycle. Use a new kit copy for reruns (the export refuses an existing operator directory).

## 2. Stage the first asset, then all six

```bash
python3 tools/build_stage.py --asset plant --static-only
```

This creates front/right/rear/left JSON scenes with actual local Operator pose GLB, building, ground grid, shared 65°/0° camera and 12-unit vertical span at 768×768 (64 source px/tile, equivalent to 16 game px/tile after 4:1 downsampling). No per-asset camera normalization. Static clearance is derived from the maximum sampled character radius, with at least the 3 px collision half-width plus margin. For full staged and walking review use a fresh kit copy, or preserve and explicitly remove only previous `lab-*.json` and `lab-index.json` before rebuilding (the generator refuses to overwrite scenes):

```bash
python3 tools/build_stage.py --asset all --speed 2
```

All six buildings plus two shared-density lineup scenes are registered. Walking paths are rounded rectangles outside the footprint, with rounded corners and length approximately a multiple of the actual 4-tile native walking stride. Default is slow review walking (2 tiles/s, 24 FPS); `--speed 7.5` uses actual RC32 walking speed. The source walk pose cycle is sampled discretely and phase-driven by distance; review foot sliding and seam, not claimed resolved. If calibrated character radius makes the route too large, increase `--span` for the entire batch, and increase `--edge` proportionally to retain density. Frame count scales with route length/speed. These are review scenes, never clean production sprites.

For a new structure, copy its powered GLB into `assets/`, copy its compatible Scene Composer production manifest to `templates/`, and register `asset`, square `footprint` (tiles), `template` in `structures.json`. This v1 supports square footprints only, centered ground origin, +Y up, +Z front. For new batch lineup, extend the series key mapping in `build_stage.py` (only S01/S02 predefined). Asset-specific local lights from the template are retained on individual stages; lineup uses global lights only.

## 3. Capture with the existing local service
Use your current v2.2 backend, usually port 8766. If its project root is the parent of this kit:

```bash
python3 tools/capture_lab.py preflight --asset plant --prefix ART-LAB-01 --out evidence/preflight-plant
python3 tools/capture_lab.py static --asset plant --prefix ART-LAB-01 --out evidence/static-plant
```

If the service root is already ART-LAB-01, omit `--prefix ART-LAB-01`. Change `--port` if required. To open manually, select `lab-plant-front.json` from the service workspace. Review the four static captures before submitting animation frames. After building the full sequence:

```bash
python3 tools/capture_lab.py static --asset all --prefix ART-LAB-01 --out evidence/static-all
python3 tools/capture_lab.py loop --asset plant --prefix ART-LAB-01 --out evidence/loop-plant
ffmpeg -framerate 24 -i evidence/loop-plant/plant/frames/%04d.png \
  -c:v libx264 -pix_fmt yuv420p evidence/plant-walk.mp4
```

Static captures default to Cycles/32 samples; loop defaults to EEVEE to minimize per-frame render cost. Use `--engine cycles --samples 16` for matched lighting if needed. FFmpeg is optional and must be installed locally. Use the FPS recorded in `lab-index.json` if changed. Each frame is a separate Scene Composer render job, so a slow review loop is potentially many jobs; start with one building. Client submits serial jobs, stores revisions, source inspections, spatial results, PNGs and logs, and checks source fingerprints again after render. Timeout does not cancel the service job. Do not edit source assets during capture. Do not expose backend publicly.

## 4. Running clip finding
The exact supplied `Running.fbx` has 65 matching bones and 315 animation curves, but over 2.533 seconds its hip root moves approximately 429 cm in X and -126 cm in Z, drops to approximately 15 cm (from 87 cm), and has an unwrapped local rotation excursion exceeding 360°. These source curves strongly suggest a compound action/roll rather than a straight repeating sprint; not visually confirmed. The file is preserved in `source/` but excluded from the 3D walking loop. `Walking.fbx` has forward root motion of approximately 155 cm; the pipeline normalizes travel, rather than treating it as in-place. `Idle.fbx` has a 4-second clip with body turning; a selected frame is used for staging. These are matching rigs but not proof of correct Blender deformation.

## 5. Actual native previews included now
`native/*-review.gif` and `native/*-game-speed.gif` use the actual RC32 directional running sprites, not an invented character or FBX render, and the exact S01 powered sprite captures. The terrain grid uses actual game paving. Game-speed is approximately 15 tiles/s, review is one-quarter speed. GIF time step 40 ms (25 FPS). Native base 160×144 displayed at 3×; no relative resizing. A simple rear/front painter rule is applied purely to demonstrate a candidate occlusion behavior. This is not the native renderer. S02 has no supplied production capture images, so no fake native S02 mockups were generated. Regenerate using `tools/native_preview.py RC32-source.zip S01-captures.zip --out native-new` (requires numpy/Pillow).

## 6. Acceptance gates
- Source rig identity: 65 names/hierarchy matched all supplied FBXs; skin 52 clusters in the T-pose; motion files have no meshes. Blender visual compatibility still pending.
- 3D static comparison: actual Operator, doorway/bay and relative scale; verify camera/perspective and ground pivot. Current 2x2 facilities were flagged too small in prior native review. Do not silently enlarge collision footprints or shrink Operator.
- 3D walking loop: front/rear/side obstruction, clearances, seam, no visual geometry intersection. Need a confirmed straight in-place running clip to replace this provisional walk loop with actual 3D sprint.
- Native runtime: collision/draw order, palette, sprite anchor, performance and true mGBA evidence remain separate. Nothing here closes native acceptance. Maintain original clean production sprites and original roadmap.

Return `operator-calibration.json`, `lab-index.json`, the static evidence directory and optionally a short loop MP4 for review. Include any Blender import errors/logs rather than substituting unrelated geometry.
