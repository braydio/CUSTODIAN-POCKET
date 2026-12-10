# PT3B.3 — Two parallel adaptive recording workers

## Scope and parents
PT3B.2 owner-reported pass at eda6e51da27136e861a4cd821d548d91edb689c5, [disposition](evidence/PT3B2_DISPOSITION.json). PT3B.1 and PT3A.8 lineage locally verified. Archive bytes not independently available to orchestrator; local offline preflight verifies pinned archives, original traces and serial frame indexes. No parent native rerun needed. No main/gameplay/adapter/policy/CI edits.

Launch exactly two separate Python processes, each executing the unchanged PT3B.2 record path in its own native lane with independent ROM copy, FIFO, HOME/XDG/runtime, captures and encoder output. Synchronize at native supervisor entry (45s barrier); observe both distinct live native children using Linux /proc identity/start ticks, parent PID, separate process group/session and reverse recheck. Record the overlap sample and both supervision intervals; report interval intersection, not exact CPU simultaneous execution duration. Both children must reap normally. Use disjoint affinity masks (two logical CPUs per worker if six or more allowed, otherwise one each; refuse fewer than two). Increase nice by five; no display variables. Batch limit 900s; original native wall60s/stall10s, FIFO send5s, boot660, frame budget3696, decisions60; encoding/probe/decode each bounded180s. Require at least 6 GiB free before batch and existing 3 GiB check per lane. No hard per-worker RAM or filesystem quota, no speedup target, no scaling beyond two workers. Do not launch replacement lanes. If one fails, let the already-started peer reach its own bounded outcome; preserve both logs. On handled cancellation/timeout signal only owned worker groups and identified live native child groups; no global process kill. No production or user-save changes.

## Gate 1 — isolated checkout and tests
Use exact HEAD supplied by orchestrator; fast-forward only. Preserve unrelated assets, no reset/clean/rebuild/retry.

```bash
set -euo pipefail
git status --short
test "$(git branch --show-current)" = playtesting
git fetch origin playtesting
# git merge --ff-only <orchestrator execution HEAD>
git rev-parse HEAD
test "$(git rev-parse HEAD:tools/playtest/parallel_recording.py)" = d2a6237f752d8bbc502eb44847267c19e2aef478
test "$(git rev-parse HEAD:tools/playtest/test_parallel_recording.py)" = 10683e3b3a856804a465c89ae5bf4fa5deabff7a
OUT="$(mktemp -d)"
python3 -m py_compile tools/playtest/parallel_recording.py tools/playtest/test_parallel_recording.py
python3 -m unittest discover -s tools/playtest -v 2>&1 | tee "$OUT/unit-tests.txt"
```
Expected 208/208 (200+8). Linux required. Tests cover CPU allocation, actual /proc identity, mocked liveness/overlap, case archive membership, atomic barrier. Source reviewed; new suite not executed by orchestrator.

## Gate 2 — offline serial lineage
```bash
EVIDENCE="$HOME/Downloads/PT3A8-adaptive-extractor-industry-evidence.zip"
PARENT="$HOME/Downloads/PT3A7-adaptive-extractor-evidence.zip"
INDUSTRY="$HOME/Downloads/PT3A6-adaptive-industry-evidence.zip"
PACKET="$HOME/Downloads/PT3B1-headless-recording-evidence.zip"
SERIAL="$HOME/Downloads/PT3B2-adaptive-headless-recording-evidence.zip"
sha256sum "$EVIDENCE" "$PARENT" "$INDUSTRY" "$PACKET" "$SERIAL"
python3 tools/playtest/parallel_recording.py preflight --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --packet "$PACKET" --serial "$SERIAL" --output "$OUT/preflight" | tee "$OUT/preflight.txt"
```
Use corrected PT3A.8 archive path if its filename differs, no rewriting. Required SHA256s, in order:
- c78371cc448600345ab920f0b7e299b6c6a6b0f8ebe6ca74991d3a5d11506874
- 176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2
- b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435
- 9b5d7d19d7fcc4d159546e96bb15a8d21302d6c9b973d42ff25e6974d427762e
- 766edd89d63ccfbe394473a6a73b3b82cb8950148f7d6af2556b5e6dcb1ed08c

Expected PARALLEL_RECORDING_PREFLIGHT_VALID, native_executed=false, ADAPTIVE_RECORDING_PREFLIGHT_VALID parent, 3601/3649 frame hashes. Serial ZIP 339 members; one per-case artifact by basename under exact short-A/late-A path component. Prior archive layout not independently inspected; stop on layout mismatch, report member listing, do not repack or edit. Serial MP4 SHA short b6f88b6b25579acd412d5fd468ab275af0f9d1f76b4e7f84f68d6d5292142af5, late 512267cc7bf90c27af1b951e1435b96bb9d9d98c8c162bf2c1e8eb8a0b44949b. Verify nine traces/reports, checkpoint payload hashes and ready markers versus PT3A.8, serial video probe and frame indexes; serial MP4 bytes hashed but not decoded again.

## Gate 3 — runtime and capacity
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
python3 -c 'import os; print(sorted(os.sched_getaffinity(0)))'
```
Same pins as [PT3A.8](ITERATION_PT3A_8.md), linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83. At least two available logical CPUs and 6 GiB free. Record FFmpeg/ffprobe versions and actual executable hashes. No substitute runtime.

## Gate 4 — two-worker parallel batch
```bash
env -u DISPLAY -u WAYLAND_DISPLAY python3 tools/playtest/parallel_recording.py batch --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --packet "$PACKET" --serial "$SERIAL" --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --root "$OUT/batch" 2>&1 | tee "$OUT/batch.txt"
```
Expected PARALLEL_ADAPTIVE_RECORDING_MATCHED, two workers, both exit0, observed_simultaneous_native_processes=true, positive native supervision overlap, both PARALLEL_LANE_MATCHED and full serial frame parity. Short-A 3600 frames/3601 PNGs/93 checkpoints/49 markers/handoff942/144 heartbeats; late-A 3648/3649/90/46/990/146. Exact PT3A.8 trace parity and PT3B.2 all 7250 serial frame hashes. Both MP4s H264 480x320 exact rate262144/4389, decoded fully. MP4 byte parity reported, not required. No throughput threshold. Inspect worker stdout in batch/control; no retries or standalone worker invocation.

## Gate 5 — offline repeat verification
```bash
python3 tools/playtest/parallel_recording.py verify --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --packet "$PACKET" --serial "$SERIAL" --root "$OUT/batch" | tee "$OUT/verify.json"
sha256sum "$ROM"
git status --short
find "$OUT/batch/native" -name gameplay.mp4
```
Same combined status; checks raw frame sequence again, original adaptive verifier, overlap/ownership receipt, CPU disjointness and video hash/probe. No emulator rerun. Preserve actual timings, no speedup claim without comparable serial wall time.

## Return
PT3B3-parallel-headless-recording-evidence.zip: exact HEAD/blobs, 208-test transcript, preflight and lineage receipts, runtime/CPU/disk preflight, batch/control JSON and both stdout logs (redact personal paths); both complete standard PT3B.2 evidence lanes including seed, final scenario, manifest, environment, process, input/scalar/tile CSVs and reports, events, decisions, original checkpoints and ready markers, lane/recording/video reports, frame indexes, both MP4s and hashes, combined verification, source ROM SHA, final checkout status. Include overlap sample and interval receipts, report desktop usability. Retain all 7250 raw recording PNGs locally; exclude ROM/save/ELF/native binaries/generated Lua/FIFO/runtime directories and personal paths from shared ZIP. Report ZIP SHA256. If any gate fails preserve first failure and stop, no retries. Independent archive audit still requires accessible attachments; copy to approved non-repository staging directory without changing bytes if upload roots restrict Downloads.

After acceptance prioritize a broader gameplay objective (industrial expansion or military readiness) rather than further general infrastructure polishing.
