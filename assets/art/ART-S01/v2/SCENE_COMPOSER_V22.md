# ART-S01 — Scene Composer v2.2 RC1 capture bridge

Companion to ART-S01 v2. No model changes or service patches. Tested against the supplied v2.2 RC1 Python backend, not the user's running desktop instance.

## Local startup

From the extracted service directory:
```bash
export SCENE_COMPOSER_PROJECT_ROOT=/absolute/path/to/ART-S01-v2
export SCENE_COMPOSER_PORT=8766
python3 backend.py --port 8766
```
Reuse an already running backend instead of starting a second one. Keep port 8765 proxy separate. Do not expose the loopback backend publicly. Blender must be installed or set via BLENDER_BIN.

## Batch captures

Run capture.py using Python standard library only. --prefix is the kit's path relative to backend project root; omit when root is the kit. Use new output directories.
```bash
python3 capture.py preflight --out evidence/preflight
python3 capture.py review --out evidence/review
python3 capture.py clay --out evidence/clay
python3 capture.py depth --out evidence/depth
# Only after visual approval and Operator calibration:
python3 capture.py production --out evidence/production
```
Review: six 1200px states at 32 Cycles samples. Diagnostics: three powered scenes, 640px/16 samples; depth 4–10 world units. Production: six 512px scenes at 128 samples. Serial jobs save revision, asset inspection, bounds, manifest, PNG, log, status and hashes; production also saves .blend and production.zip if available. Avoid modifying assets while rendering; post-job checks are not an atomic asset lock. Timeout does not cancel a running job. Only preflight was tested with this client here.

## Confirmed contract

- Orthographic fov is vertical span; Blender sets horizontal ortho_scale=fov*aspect. Square fov=4, 512px implies 128 px/unit; 2-unit width=256 source px=32 native px. All six scene manifests and conservative projected bounds passed; powered/unpowered pairs match. Proposed ground pivot (32,36) still needs actual marker/Operator capture.
- Use main camera render_scene, not production.directions, which auto-frames each object at 35-degree elevation.
- Production passes: depth, normal, emission, object-mask (32-bit EXR); layers: foreground, midground, background (isolated manifest object groups). No dedicated shadow-catcher pass. Single grouped GLB cannot separate roof/base without separate objects. Object masks identify groups, not submeshes. Fork production scene, set production.passes explicitly, keep directions=0, validate and render; download production.zip. Actual Blender compositor compatibility needs verification.
- Preview depth is display-referred diagnostic; use EXR for metric compositing. Matched previews can pin reference_path and reference_revision, then contact_sheet; use require_matched=false only for deliberate differences. Job IDs expire on backend restart.
- After acceptance, use existing tools/prepare_sprite.py on PNGs; candidate only, not native packed art.

## Local MCP

19 tools, server version 2.2.0-rc.1. From service directory with backend running:
```bash
codex mcp add scene-composer -- python3 "$PWD/mcp_server.py" --port 8766
claude mcp add --transport stdio --scope user scene-composer -- python3 "$PWD/mcp_server.py" --port 8766
```
Local registration alone does not give ChatGPT access. Follow AGENT_BRIDGE.md private tunnel instructions if supported by account/workspace. Do not publicly forward backend.

## Validation

93 Python tests passed; 16 selected Node construction/cinematic tests passed; six production manifest and static bounds checks passed directly and over live local HTTP. Blender unavailable here. Browser, native rendering, actual desktop and tunnel connection, Operator calibration and GBA integration pending. No service or game source changed.
