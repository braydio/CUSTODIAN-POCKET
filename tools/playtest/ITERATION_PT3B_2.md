# PT3B.2 — Live adaptive headless recording parity

## Parent and scope
PT3B.1 owner-reported pass at a117b71f2e13abcaa81bd66b50018f6ffcb66cdc, recorded in [disposition](evidence/PT3B1_DISPOSITION.json). PT3A.8 local lineage reported verified. Independent archive review remains pending because upload control rejected the Downloads path. No parent native rerun required. Local offline preflight reconstructs PT3A.8 lineage and checks exact PT3B.1 archive, video hash, report, probe and full-frame index against short-A baseline. It does not independently decode the parent MP4; new MP4s are decoded in their entirety.

Run only short-A then late-A, using unchanged adaptive policy, original 60s wall/10s stall/5s decision transport bounds, max3696 frames/60 decisions and 660 boot. Direct emu:screenshot for frame zero and every completed replay frame; do not call screenshot(name) wrapper, which records scalar/tile telemetry. Existing generated Lua is instrumented after canonical install via scoped Python patch of install only. Native runner, game, policy, existing source files and CI unchanged. No generalized autonomy, audio, FPS or release acceptance. Parallelism is next, not part of this gate.

## Gate 1 — source / offline regression
Use isolated playtesting checkout and exact execution HEAD supplied by orchestrator. Preserve unrelated work. No force/reset/clean or retry.

```bash
set -euo pipefail
git status --short
test "$(git branch --show-current)" = playtesting
git fetch origin playtesting
# git merge --ff-only <orchestrator execution HEAD>
git rev-parse HEAD
test "$(git rev-parse HEAD:tools/playtest/adaptive_recording.py)" = 7d13d3891198288d50e2a389cdc653161ad6799d
test "$(git rev-parse HEAD:tools/playtest/test_adaptive_recording.py)" = 7262c46bb5615edd655f02bee6e2255036ed1103
OUT="$(mktemp -d)"
python3 -m py_compile tools/playtest/adaptive_recording.py tools/playtest/test_adaptive_recording.py
python3 -m unittest discover -s tools/playtest -v 2>&1 | tee "$OUT/unit-tests.txt"
```

Expected 200/200 (192+8). New tests include actual short and late generated-engine construction with synthetic config, reversible exact hook insertion, archive ambiguity and frame-index checks. Source reviewed; suite not executed by orchestrator. Stop on first failure.

## Gate 2 — offline parent evidence
```bash
EVIDENCE="$HOME/Downloads/PT3A8-adaptive-extractor-industry-evidence.zip"
PARENT="$HOME/Downloads/PT3A7-adaptive-extractor-evidence.zip"
INDUSTRY="$HOME/Downloads/PT3A6-adaptive-industry-evidence.zip"
PACKET="$HOME/Downloads/PT3B1-headless-recording-evidence.zip"
sha256sum "$EVIDENCE" "$PARENT" "$INDUSTRY" "$PACKET"
python3 tools/playtest/adaptive_recording.py preflight --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --packet "$PACKET" --output "$OUT/preflight" | tee "$OUT/preflight.txt"
```
Point EVIDENCE at superseding archive if its actual filename differs; do not overwrite original. Required SHA256s in order:
- c78371cc448600345ab920f0b7e299b6c6a6b0f8ebe6ca74991d3a5d11506874
- 176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2
- b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435
- 9b5d7d19d7fcc4d159546e96bb15a8d21302d6c9b973d42ff25e6974d427762e
PT3B.1 MP4 b6f88b6b25579acd412d5fd468ab275af0f9d1f76b4e7f84f68d6d5292142af5.
Expected ADAPTIVE_RECORDING_PREFLIGHT_VALID, native_executed=false, PT3A8_LINEAGE_VERIFIED, 3601 reference frame hashes. Parent archive contains one each gameplay.mp4, recording-report.json, video-probe.json, video-frame-index.json, inputs.csv by basename. If packet layout differs stop and report rather than repack or change pins.

## Gate 3 — runtime
```bash
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" tools/playtest/scenarios/rc35e-joined-transfer.json tools/playtest/telemetry/rc35e.joined-transfer.schema.json
ldd "$RUNNER"
ffmpeg -version
ffprobe -version
ffmpeg -hide_banner -encoders > "$OUT/encoders.txt"
grep libx264 "$OUT/encoders.txt"
df -h "$OUT"
```
All PT3A.8 runtime hashes unchanged (see ITERATION_PT3A_8.md). Check actual linked libmgba SHA256 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83. FFmpeg/ffprobe with libx264, record versions and hashes. Minimum 3 GiB free before each lane; retain full sequences. No installs/rebuilds/substitutions.

## Gate 4 — short-A adaptive native recording
```bash
record_lane() {
  env -u DISPLAY -u WAYLAND_DISPLAY python3 tools/playtest/adaptive_recording.py record --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --packet "$PACKET" --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --root "$OUT/native" --case "$1" 2>&1 | tee "$OUT/$1-record.txt"
}
record_lane short-A
```
Expected ADAPTIVE_HEADLESS_RECORDING_VALID, exit0, 3600 replay frames, 3601 native frame PNGs, 93 baseline PNGs, 49 decision markers, handoff942, 144 heartbeats; exact nine raw/report artifact bytes, checkpoint hashes and ready-marker bytes against original short-A. All 3601 raw frame hashes equal fixed PT3B.1 frame index. H264 480x320 3600 decoded frames, exact 262144/4389 rate, full decode, unchanged ROM. No requirement for MP4 bytes to equal parent encoding. Review after run; stop on first failure.

## Gate 5 — late-A
```bash
record_lane late-A
```
Expected same verdict, 3648 replay frames, 3649 native frame PNGs, 90 checkpoints, 46 markers, handoff990, 146 heartbeats. Exact late-A baseline trace/checkpoint/marker parity. No full-frame index exists for prior late-A; require all 90 checkpoint hashes and new complete indexed frame sequence. Full video decode and unchanged ROM. Do not compare raw frame sequences across timing variants.

## Gate 6 — offline combined verification
```bash
python3 tools/playtest/adaptive_recording.py verify --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --packet "$PACKET" --root "$OUT/native" | tee "$OUT/variation.json"
sha256sum "$ROM"
git status --short
```
Expected ADAPTIVE_RECORDING_VARIATION_MATCHED, exit0, 7248 replay/encoded frames, 7250 raw recording PNGs, 183 normal checkpoints, 95 markers, 7250 scalar and tile rows each. Both individual canonical native verifiers reconstructed. Combined verifier rehashes raw recording PNGs and MP4s, checks archived video probe and exact baseline parity; it does not decode MP4 a second time. No new emulator in this gate.

## Return and stops
Return PT3B2-adaptive-headless-recording-evidence.zip: exact HEAD/blobs and full unit-test transcript; preflight receipt, lineage closure, runtime pins/version receipt; each seed/final-scenario, manifest/environment, inputs/result/process/replay reports, scalar/tile CSVs and reports, events, decisions, adaptive verdict, normal checkpoints and ready markers, lane-verifier, video-frame-index, video-probe, recording-environment/report, both MP4s and hashes, stdout/exits, combined verification and final ROM/status. Retain all 7250 recording PNGs locally, no repository upload; preserve first failure and stop, no retry. Exclude ROM/save/ELF/binaries/generated Lua/FIFO/runtime dirs and personal absolute paths. If upload control rejects Downloads, copy (do not move) into an approved non-repository workspace staging directory; return exact ZIP SHA and accessible attachment if possible. Report whether display remains free. PT3B.3 serial-vs-parallel isolated workers after disposition; no automatic main merge.
