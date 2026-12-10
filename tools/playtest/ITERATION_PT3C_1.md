# PT3C.1 — Industrial capacity and manufacturing catalogue discovery

## Parent and scope
PT3B.3 owner-reported native pass at cfaf52f74a0bb37f6557260026064026355f2f1d, [disposition](evidence/PT3B3_DISPOSITION.json). Two simultaneous native children, 11.607452 s supervision overlap, 29.049323 s batch elapsed, 7250 serial frame hashes matched. Independent archive review pending (upload restriction). Close the infrastructure sequence operationally. No parent rerun. RC35E remains the immutable calibrated gameplay baseline, not the current development release. No changes to main, game, native runner, policy, saves or CI.

Two new fixed legal-input gameplay probes, not a new general autonomous policy. Both reconstruct accepted short-A prefix from the corrected PT3A.8 archive, then branch. The capacity probe preserves all 3600 baseline frames and appends 3600+600 neutral frames (7800 total). The factory probe preserves the first 990 frames, through known Factory catalogue entry after extractor confirmation, then performs seven direction taps (RIGHT, DOWN, LEFT, DOWN, RIGHT, DOWN, LEFT; 6 held + 30 released frames each), total 1242. No placement, crafting or save commands after either prefix. Direction sequence is a bounded discovery probe, not a claim of complete coverage or a priori item order. Capture actual menu labels, costs, shortages, prerequisite and selection visibility in visual review. RC35D.1 release documents categories, directional navigation and costs/lock visibility; RC35E retains them. See pinned upstream [RC35D.1](https://github.com/braydio/CUSTODIAN-POCKET/blob/ad7fb7b4767e94faec060bb9b536b27fc261941b/releases/rc35d1/RELEASE.md) and [RC35E](https://github.com/braydio/CUSTODIAN-POCKET/blob/ad7fb7b4767e94faec060bb9b536b27fc261941b/releases/rc35e/RELEASE.md). Actual standalone game.c bytes unavailable in repo; no new recipe/price/layout assumptions. Source archive if available may be supplied for next manufacturing build; not necessary for this probe.

Read-only dense telemetry using existing exact-ROM infrastructure scalar schema and the five previously calibrated anchors (original route remains schema calibration reference, not a new route schema). Scope the telemetry FRAME_CAP increase to 7800 inside this module only; existing tests/default cap unchanged. Direct per-frame screenshot hook avoids duplicate telemetry. Native boot660, frame budget exactly scenario length, wall180s/stall20s; encoding/probe/decode each180s; 3 GiB free before each run. Fixed schedule, fresh isolated runtime, no persistent save. No independent hidden-state decisions or memory writes. Sequential cases for first discovery, no need to reprove concurrency. Stop on first harness failure, preserve evidence. No speed/FPS/audio/raid/whole-campaign claims.

## Gate 1 — source and offline tests
In isolated playtesting checkout, fast-forward only to exact orchestrator HEAD; preserve unrelated assets, no reset/clean/rebuild/retry.
```bash
set -euo pipefail
git status --short
test "$(git branch --show-current)" = playtesting
git fetch origin playtesting
# git merge --ff-only <exact orchestrator HEAD>
git rev-parse HEAD
test "$(git rev-parse HEAD:tools/playtest/industrial_probe.py)" = c95186b5c16753d001306e5ef763e4178c101ae6
test "$(git rev-parse HEAD:tools/playtest/test_industrial_probe.py)" = 02a74d50e0423dc6482203dec3176bdf88e3a82a
OUT="$(mktemp -d)"
python3 -m py_compile tools/playtest/industrial_probe.py tools/playtest/test_industrial_probe.py
python3 -m unittest discover -s tools/playtest -v 2>&1 | tee "$OUT/unit-tests.txt"
```
Expected 216/216 (208+8). Source reviewed, suite not run by orchestrator. Synthetic tests cover schedule boundaries, neutral suffix, stable capacity, short dwell, interruption, overflow/decrease and menu-state separation.

## Gate 2 — baseline and scenario preflight
```bash
EVIDENCE="$HOME/Downloads/PT3A8-adaptive-extractor-industry-evidence.zip"
PARENT="$HOME/Downloads/PT3A7-adaptive-extractor-evidence.zip"
INDUSTRY="$HOME/Downloads/PT3A6-adaptive-industry-evidence.zip"
sha256sum "$EVIDENCE" "$PARENT" "$INDUSTRY"
python3 tools/playtest/industrial_probe.py preflight --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --output "$OUT/preflight" | tee "$OUT/preflight.txt"
```
Use corrected PT3A.8 path if different. Required SHA256s in order c78371cc448600345ab920f0b7e299b6c6a6b0f8ebe6ca74991d3a5d11506874, 176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2, b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435. Expected INDUSTRIAL_PROBE_PREFLIGHT_VALID, native_executed=false, PT3A8_LINEAGE_VERIFIED, capacity 3600 prefix/7800 total/95 normal checkpoints, factory 990 prefix/1242 total (preflight computes actual checkpoint count). Retain both generated scenario hashes. New runtime results not predicted.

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
Same pinned runner/core/ROM/validation/route/schema as [PT3A.8](ITERATION_PT3A_8.md), including resolved libmgba SHA256 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83. FFmpeg/ffprobe libx264, record versions/hashes, minimum 3 GiB free before each case. If runner refuses longer replay budget preserve exact error; no rebuild. Native adapter source accepts up to 36000 replay frames.

## Gate 4 — storage capacity and upstream observations
```bash
probe_lane() {
  env -u DISPLAY -u WAYLAND_DISPLAY python3 tools/playtest/industrial_probe.py run --evidence "$EVIDENCE" --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --root "$OUT/native" --case "$1" 2>&1 | tee "$OUT/$1-run.txt"
}
probe_lane capacity
```
Expected evidence status INDUSTRIAL_PROBE_EVIDENCE_VALID, 7800 replay/encoded frames, 7801 scalar/tile rows and raw recording PNGs, 95 normal checkpoints, 284 heartbeats, exact baseline CSV/checkpoint prefix through3600, original transfer oracle valid, fully decoded H264 480x320 exact262144/4389 rate. Start raw storage6, capacity20 per existing oracle. Report actual first-full frame, stock transitions, stable full frame-observation count, upstream extractor output maximum, belt raw samples, any disruption. CAPACITY_STABLE_600_PLUS_FRAMES means at least600 consecutive frame observations at capacity while stable; CAPACITY_REACHED_SHORT_DWELL, CAPACITY_NOT_REACHED_WITHIN_BUDGET and CAPACITY_WINDOW_INTERRUPTED are valid measurements not a saturation pass. CAPACITY_INVARIANT_FAILED (raw stock over20, or decrease within otherwise stable neutral observation) is a candidate gameplay finding, not automatically established root cause. Stop before next case on invariant failure; return full available case report/video. Do not increase wait or improvise. No exact conservation or causal backpressure assertion. Review actual gameplay recording and report whether HUD makes a full buffer distinguishable.

## Gate 5 — manufacturing catalogue discovery
```bash
probe_lane factory
```
Expected INDUSTRIAL_PROBE_EVIDENCE_VALID, 1242 replay/encoded frames, 1243 scalar/tile rows and raw recording PNGs, 66 heartbeats, exact baseline prefix through990, known extractor-highlighted Factory entry, eight release-boundary views including initial entry. FACTORY_NAVIGATION_CAPTURED means category retained and carried inventory/active/store unchanged; unknown highlights remain unknown (no new recognition signatures guessed). FACTORY_NAVIGATION_CONTEXT_DIVERGED or FACTORY_NAVIGATION_STATE_CHANGED is an actual observed finding, not automatic harness failure. No manufacturing claim. Inspect eight raw screenshots (nearest-neighbor enlarge for viewing only); provide per-view selected name, displayed material cost, readiness/lock/shortage text, and confusing/clipped labels if any. Specifically report whether Metal/Parts Fabricator was reached, actual button path, displayed construction price and requirements. If not visible say not reached; do not add unscheduled inputs. Full video decode and source ROM unchanged.

## Gate 6 — offline evidence verification
```bash
python3 tools/playtest/industrial_probe.py verify --evidence "$EVIDENCE" --root "$OUT/native" | tee "$OUT/verify.json"
sha256sum "$ROM"
git status --short
find "$OUT/native" -name gameplay.mp4
```
Expected INDUSTRIAL_PROBE_EVIDENCE_MATCHED, exit0, 9042 encoded frames and 9044 recording PNGs/observations across two cases. Recomputes raw prefix, telemetry, tile alignment, outcome, frame hashes and MP4 fingerprints; checks archived video probe, not a second full decode. Evidence validity separate from gameplay finding. If only capacity lane available after failure return it rather than invent a combined pass.

## Evidence return
PT3C1-industrial-probe-evidence.zip: exact HEAD/blobs, 216-test transcript, baseline/lineage/preflight and both scenario files/hashes, runtime receipt, per-case manifest, input/result/process/replay, scalar/tile CSVs, telemetry/event reports, normal checkpoint PNGs, frame index, probe/outcome report, MP4/hash, stdout/exits, combined verifier, final source ROM and status. Include actual capacity transitions/interruptions and eight-view manufacturing menu review (label/cost/readiness/path). Keep all 9044 raw recording PNGs locally. Exclude ROM/save/ELF/binaries/generated Lua/FIFO/runtime dirs and personal absolute paths. Report ZIP SHA256, size/member count. Prior archive upload issue does not prevent local evidence gates; no repeated upload attempts necessary if inaccessible. No native retry or local source edits. Next PT3C.2 use observed manufacturing price/menu sequence and available carried-resource budget to design a concrete metal fabrication objective; if source archive is available supply its exact d10524754599d896e618ad85a40118bb1e01963b57a7711c85736c4a651fd51e SHA256 for inspection.
