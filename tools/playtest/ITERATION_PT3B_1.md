# PT3B.1 — Headless continuous recording (fixed replay)

## Parent disposition
PT3A.8 original archive independently audited: [disposition](evidence/PT3A8_DISPOSITION.json), commit d49e1f1b6c15949f16c223ba3e32341811b13ac1. Owner reports superseding archive SHA256 c78371cc448600345ab920f0b7e299b6c6a6b0f8ebe6ca74991d3a5d11506874, 636 members/635 indexed payloads and all four original seeds; parent PT3A.7 and PT3A.6 archives reportedly attached. Reviewer cannot access those three new attachments, so formal independent lineage closure remains pending. Do not rerun PT3A.8 native lanes to close this evidence gap. Local offline lineage gate below reconstructs canonical fixture, verifies all native lanes against the actual parents, validates original seeds, and compares combined verdict. Return its receipt and the three archives for independent acceptance. New recording is authorized conditional on passing local gates; not a claim of independent closure.

## Scope
One fixed short-A replay of 3600 completed emulator frames on pinned RC35E. Record native PNG at each completed frame plus initial frame using generated Lua only; no native adapter edits. Encode completed frames 1..3600 to silent 480x320 H264 MP4 at exact GBA rate 262144/4389, nearest-neighbor 2x upscale, no monitor, audio or desktop capture. Compare all original 93 checkpoint hashes and input bytes, plus frame-index checkpoint hashes, with PT3A.8 short-A. Verify decoded count, rate, dimensions and full decode. This is fixed-schedule video infrastructure, not a new adaptive run or proof of unchanged privileged telemetry. Parallelization and native streaming are subsequent work.

## Gate 1 — isolated source
From the existing isolated playtesting checkout, fetch origin playtesting and fast-forward only to the exact handoff commit supplied by orchestrator. Verify HEAD and implementation/test blobs supplied by orchestrator, preserve unrelated untracked assets, stop on mismatch. No force, reset, clean, edits, rebuild or retry.

```sh
set -euo pipefail
git status --short
git fetch origin playtesting
# git merge --ff-only <exact handoff SHA>
git rev-parse HEAD
git rev-parse HEAD:tools/playtest/headless_recording.py
git rev-parse HEAD:tools/playtest/test_headless_recording.py
OUT="$(mktemp -d)"
python3 -m py_compile tools/playtest/headless_recording.py tools/playtest/test_headless_recording.py
python3 -m unittest discover -s tools/playtest -v 2>&1 | tee "$OUT/unit-tests.txt"
```
Expected 192/192 tests (186+6). Orchestrator has not executed the new suite; stop on first failure.

## Gate 2 — actual parent lineage, offline
```sh
EVIDENCE="$HOME/Downloads/PT3A8-adaptive-extractor-industry-evidence.zip"
PARENT="$HOME/Downloads/PT3A7-adaptive-extractor-evidence.zip"
INDUSTRY="$HOME/Downloads/PT3A6-adaptive-industry-evidence.zip"
sha256sum "$EVIDENCE" "$PARENT" "$INDUSTRY"
python3 tools/playtest/headless_recording.py lineage --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --output "$OUT/lineage" | tee "$OUT/lineage.txt"
```
The superseding archive must match c78371cc448600345ab920f0b7e299b6c6a6b0f8ebe6ca74991d3a5d11506874; PT3A.7 176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2; PT3A.6 b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435. If corrected archive has another filename point EVIDENCE to that existing file; never overwrite either original. Expected PT3A8_LINEAGE_VERIFIED, four seed SHA256s, fixture 0a185d5f0b3bfd813c0d73c831c610766b2900b8f187a02df9a643c735b3bb5d, combined ADAPTIVE_EXTRACTOR_INDUSTRY_VARIATION_MATCHED. Exit 0. No native process. Preserve closure.json.

## Gate 3 — runtime and encoding preflight
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL"
ldd "$RUNNER"
ffmpeg -version
ffprobe -version
ffmpeg -hide_banner -encoders > "$OUT/encoders.txt"
grep libx264 "$OUT/encoders.txt"
df -h "$OUT"
```
Same eight artifact hashes and native runtime as [PT3A.8](ITERATION_PT3A_8.md), including linked core selected by ldd. FFmpeg/ffprobe must be locally installed with libx264. At least 3 GiB free at output location. Record actual executable version/hash, no automatic installation or substitute. Synthetic six-frame encoding using exact encoding parameters passed in reviewer environment; full native capture not yet executed.

## Gate 4 — single headless recording
```sh
env -u DISPLAY -u WAYLAND_DISPLAY python3 tools/playtest/headless_recording.py record --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --output "$OUT/record" 2>&1 | tee "$OUT/record.txt"
```
Rechecks lineage before spawning child. Fresh isolated HOME/XDG; no display variables, no persistent save. 660 boot frames, 3600 replay frames, wall 180s, stall 20s, encoder/probe/decode 180s each. Expected HEADLESS_RECORDING_VALID, 3601 PNGs including initial, 3600 encoded frames, exact 93 baseline checkpoint hashes, byte-identical inputs, protocol2 normal cleanup with 144 heartbeats, complete decode, unchanged source ROM. MP4 duration about 60.27 seconds. Retain raw frames locally, do not open player as part of native execution.

## Stop and return
Stop at first failed check, no retries or adjustments; preserve artifacts and return the failure. Return exact HEAD/blobs, full 192-test transcript, closure.json, corrected and parent archives (or accessible copies), fingerprints/versions, process.json, scenario, manifest, recording-environment.json, inputs.csv, result.txt, report.json, video-frame-index.json, video-probe.json, recording-report.json, MP4 and SHA256, recording stdout and exit code, final ROM SHA and Git status. Include the 93 normal checkpoint PNGs; retain all 3601 recording PNGs locally for potential audit, not in repository. Redact host absolute paths in shared transcript copies; no ROM/save/ELF/native binaries/generated Lua/runtime directories or personal paths. Review MP4 only after run completes. No main/gameplay/adapter/CI changes. No claim of native FPS/audio/save or general autonomy. Next: instrumentation parity for adaptive runs, then bounded serial-vs-parallel test workers.
