# PT1.2B.2A — supervised headless runtime

## Parent acceptance
PT1.2B.1 accepted after independent review of the uploaded archive: SHA-256 6efe88767163e517e96f113b7c755d6c9aca2f720018a9d6f9bacb5da8e1a1aa; see evidence/PT1_2B1_ACCEPTANCE.json. Two 611-frame headless replays, identical traces at frames 180–790 and 13 matching checkpoint pairs; 30-frame budget case correctly rejected. The build records establish exact mGBA commit, compiler/dependencies and the CMake compatibility flag. Actual ROM/runner binaries were omitted from archive; their hashes are owner records. No native save, FPS, audio, whole-state determinism or gameplay acceptance. Flash unavailable is visible on the control title.

## Scope
PT1.2B.2A adds frame-heartbeat supervision, graceful cancellation, bounded escalation, output cap, fail-closed completion and post-run reference ROM hash check. Pin the exact validated mGBA source commit 26b7884bc25a5933960f3cdcd98bac1ae14d42e2 (not merely tag). Native runner emits boot/replay progress at phase start, every 30 executed frames and final remainder. The supervisor checks increasing phase-valid frame counts, including bounds and boot/replay transition. Only valid heartbeats reset stall timer. Separate wall deadline, no-progress deadline, output cap and cancel request; TERM to owned POSIX process group, KILL if it does not exit after 2s, collect bounded output and reap. External SIGINT/SIGTERM while supervisor monitors the child is treated as cancellation. No claim of arbitrary descendant or OS sandbox safety; this is for trusted local runner. Cleanup marker is evidence that native cleanup code reached its end, not proof of save integrity or all resource release. Replay CSV flushes every 30 frames; hard termination can still lose buffered data. No gameplay inputs or screenshots changed intentionally. Engine hash changes; compare fresh runs against one another, not old manifests.

Successful wrapper exit now requires child exit 0, expected final replay heartbeat, cleanup marker, valid PT1 report and unchanged reference ROM. Distinguish FRAME_BUDGET_EXHAUSTED, CANCEL_REQUESTED, WALL_TIMEOUT, STALL_TIMEOUT, OUTPUT_LIMIT, PROTOCOL_ERROR, PROTOCOL_INCOMPLETE, NATIVE_START_ERROR, NATIVE_REPLAY_ERROR, NATIVE_PROCESS_ERROR, EVIDENCE_INVALID. Incomplete reports never count as passes even if partial evidence is useful. Default wall 180s, stall 10s, grace 2s, output 64KiB. A diagnostic cancellation requests TERM on the first qualifying replay heartbeat; actual stopped frame may be later because of scheduling. No persistent save backing in this slice; PT1.2B.2B will address disposable flash/save isolation and native fault cases. Full CPU/memory/disk quotas remain future batch-work requirements. No gameplay edits, main merge, global installs or live save access.

## Local execution
Use existing isolated checkout. Preserve dirty old worktree and prior evidence.
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 24 tests: 16 prior + 8 new (normal heartbeat trace, chatter/stall, wall timeout with progress, graceful cancel, forced kill, malformed progress, output cap, completion disposition). New tests not yet executed by orchestrator. Real child processes, no ROM needed. If tests fail, stop and return logs. Native fault injection beyond budget and graceful cancellation is deferred; synthetic watchdog tests are not native crash acceptance.

Rebuild the separate local adapter using the established clean pinned source and existing build directory; do not reinstall system emulator or clone over existing directories.
```sh
SRC="$HOME/Projects/mgba-pt1-0.10.5"
BUILD="$HOME/Projects/mgba-pt1-build"
git -C "$SRC" rev-parse HEAD
git -C "$SRC" status --short
cmake -S tools/playtest/headless -B "$BUILD" -DMGBA_SOURCE="$SRC" -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build "$BUILD" --target pt1-headless -j2
RUNNER="$BUILD/pt1-headless"
"$RUNNER" --version
sha256sum "$RUNNER"
ldd "$RUNNER"
find "$BUILD" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
The prior version string remains compatible; absence of valid progress/cleanup markers from an old binary prevents completion. Record linked core identity in addition to runner binary hash (shared-library build). No global install. If dependencies/build fail, report exact first failure.

Run two fresh normal smoke tests, one short budget case and one deliberate native cancellation. Use exact recovered RC34C.3 ROM, no save.
```sh
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc34c3.gba"
VAL=tools/playtest/baselines/rc34c3.validation.json
SMOKE=tools/playtest/scenarios/rc34c3-gameplay-smoke.json
LONG=tools/playtest/scenarios/pt1-supervision-long-idle.json
sha256sum "$ROM"
for trial in A B; do
  python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SMOKE"
  echo "run $trial exit=$?"
done
```
Both expected exit 0; termination COMPLETED; final replay heartbeat 611; 29 total heartbeats (7 boot, 22 replay); cleanup_marker true, reaped true, signals empty, source_rom_unchanged true; 13 PNGs, 611 rows each, first emulator frame 180. Inspect title/world/controls. Set A/B to printed run directories and compare relative and strict as before; both expected MATCHED_BOUNDARIES. Do not edit start-screen or environment metadata to force comparability.

```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SMOKE" --budget 30
echo "short budget exit=$?"
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$LONG" --cancel-after-frames 60
echo "cancel exit=$?"
sha256sum "$ROM"
```
Short budget: exit 1, native exit 5, termination FRAME_BUDGET_EXHAUSTED, 30/611 rows, last heartbeat replay 30, cleanup marker true, reaped true; no completion. Cancellation: 12,000-frame idle scenario; exit 1, termination CANCEL_REQUESTED, SIGTERM recorded, native exit 6 expected with cleanup marker and reaped true; actual stopped frame >=60 and <12000, partial trace consistent. A forced KILL or completed replay after a late signal is not a graceful cancellation pass; report exact outcome without retrying until successful. Long idle is not a gameplay progression test. Check original ROM hash remains exact; note whether any unexpected files appeared outside disposable run directories. Do not include generated save/ROM/BIOS/binaries in packet.

## Return packet and disposition
Commit; 24-test transcript/exit; exact source, build output, runner and shared-core fingerprints, redacted ldd; A/B manifests/env/CSV/result/reports/runner-reports/PNGs plus relative/strict comparisons; short-budget and cancellation packets with process logs/exit and partial artifacts; source-ROM before/after hash. Attach one evidence ZIP and hash. No private paths or live save files. If a gate fails, return evidence for that gate. PT1.2B.2A candidate is not accepted until local runs and review. Next PT1.2B.2B: disposable flash backing with known fixture/save-path containment and native failure/cleanup acceptance; then PT1.3 latest candidate intake and PT2 telemetry. Independent gameplay development remains nonblocking.
