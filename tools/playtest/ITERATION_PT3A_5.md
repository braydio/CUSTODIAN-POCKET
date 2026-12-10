# PT3A.5 — Adaptive solar settling under varied observation timing

## Parent
[PT3A.4 acceptance](evidence/PT3A4_ACCEPTANCE.json) records the independently verified 290-member integrated native evidence archive SHA256 07dfe4a2dfe9880ec6cf3cbcb2f15ca2dd662715bbd7b8f59319167b398c3485 at corrected HEAD 86864dceafcc3a5ee26209cf3363c0ca66433b10. Corrected suite 161/161 (7.453s). All 7284 inputs, 7286 scalar and 7286 fixed-cell samples, 170 decoded/hash-matched PNGs and 82 decision markers verified by corrected joined verifier. Native pair exact, retained calibrated five anchors, stock2->6 during 900 neutral frames. Original default-schema failure and correction preserved. Fixed route accepted, not general autonomy.

## Objective
Begin moving away from predetermined timing rather than extending the fixed industrial route again. Preserve the accepted 490-frame world-entry seed and first eight guarded bootstrap command groups, exactly through the solar press at relative frame588. The older native frame594 screenshot still displayed pre-placement inventory 12/8, power0/0 and A Place even though scalar debit occurred at585. Do not repeat placement or attempt the next catalogue action on that stale display.

Two predeclared initial neutral release intervals (short=6 frames, late=42 frames) create first post-placement observations at594/630. Thereafter the same visual policy decides WAIT (12 neutral frames) or STOP; no additional physical action is allowed. Confirmation requires the accepted solar terminal visible guard: solar tool, unchanged cursor relative to the placement decision, invalid occupied site, 8/6 inventory, 0/4 power. Require two consecutive fresh captures satisfying the guard, separated by a neutral poll. Unconfirmed/unknown observation resets the streak. Every WAIT appends only a bounded neutral chunk; no arbitrary commands or hidden diagnostic values. Exhaustion at 702 replay frames or 18 decisions aborts, never reports success. No save, one supervised disposable native child, 660 boot, 30s wall, 10s stall, 5s send deadline. Lua independently bounds the permitted command sequence and neutral suffix. Controller/perception remains trusted same-process; no general process sandbox. Different timings intentionally change observation schedules, not gameplay inputs through the press or layout.

Separate retrospective check preserves exact original PT2A.2 input/scalar/PNG prefix through588, validates all subsequent masks are neutral, verifies one harvest and one placement debit and correct first subsequent simulation tick and retained power allocation. Exact source-grounded outcome harvest518, debit585, subsequent tick617, 8 scrap/6 stone, active1, gen4, demand/used/store0, mode2. Short first observation must be unconfirmed (exercise recovery); late may or may not initially be confirmed. Both must eventually confirm twice within budget. Final frame and new PNG hashes not predetermined. Independent verifier reconstructs policy from actual screenshots and compares exact complete traces within each timing pair. Cross timing equality of screenshot count or final frame is not required.

## Preflight
[Record](evidence/PT3A5_PREFLIGHT.json) pins three locally tested Git blobs. Seven new and 33 focused tests passed (0.025s combined), including the legacy tile tests missed by the original PT3A.4 preflight. Minimal pt1 HERE/sha shim; not full suite. Archive fixture uses actual stale594 and confirmed624 screenshot exemplars in synthetic sequences: short (unconfirmed x3, confirmed x2), late (confirmed x2), confirmation loss resets streak, exhaustion aborts at702. Repeated stdout byte-identical. Actual generated Lua5.4 and real FIFO/controller completed both 642-frame mock schedules, 643 aligned scalar labels each, 26/23 captures, 13/10 decisions, all post-press masks neutral, STOP and callbacks removed. Mock scalar reads zero. Not native evidence; new exact frame counts/hashes not acceptance targets. Full 168-test suite and four native trials pending.

## Local gates
From isolated playtesting checkout; unchanged Python/Pillow:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 168/168 (161+7). Stop on first failure.

```sh
PARENT="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_adaptive_solar.py "$PARENT" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
```
Expected ADAPTIVE_SOLAR_FIXTURE_VALID, native_executed=false, exit0, SHA256 1a2c216ab30b9d56482061c5c47dc83ea570bc70657c48a26484ba13bb02db2d. Fixture deliberately reuses archive examples; not native timing prediction.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" tools/playtest/scenarios/rc35e-first-transfer.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Pins: runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0; PARENT 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971; route c2fe630b33ee90b3e231d9ed230c05e359390f0250c341ee36b25f9a2e774a0b. Protocol2 mGBA0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild.

### Native first short lane
```sh
python3 tools/playtest/adaptive_solar.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --timing short --output "$OUT/short-A"
echo "short-A exit=$?"
python3 tools/playtest/verify_adaptive_solar.py "$PARENT" --output-root "$OUT" --case short-A
echo "reference exit=$?"
```
Expect ADAPTIVE_SOLAR_VALID and ADAPTIVE_SOLAR_LANE_MATCHED, exit0. One session. At frame594 first post-place observation unconfirmed, WAIT. Subsequent neutral polls at +12 until two consecutive actual confirmations, then STOP. Inspect decision captures, especially first stale and final confirmed. Preserve first failure and stop, no local policy/timing edits.

### Remaining lanes
Only after the prior lane passes, execute next and inspect its decision captures before continuing. Use the same helper with actual lane/timing:
```sh
run_lane() {
  python3 tools/playtest/adaptive_solar.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --timing "${1%-*}" --output "$OUT/$1" &&
  python3 tools/playtest/verify_adaptive_solar.py "$PARENT" --output-root "$OUT" --case "$1"
}
run_lane short-B
# After pass and visual inspection:
run_lane late-A
# After pass and visual inspection:
run_lane late-B
```
Both late lanes first post-placement capture630, same WAIT/STOP logic, no required initial recognition result. All four must satisfy retrospective oracle and exact prefix. Frame count at most702; scalar rows frames+1; screenshots equal final action windows+1; ready markers equal actual decisions (at most18); protocol heartbeat count 24+ceil(frames/30). Do not force preflight frame642 or screenshot counts.

### Combined acceptance
```sh
python3 tools/playtest/verify_adaptive_solar.py "$PARENT" --output-root "$OUT"
echo "variation exit=$?"
sha256sum "$ROM"
git status --short
```
Expected ADAPTIVE_SOLAR_VARIATION_MATCHED, exit0. Short A/B exact and late A/B exact, both pairs same accepted solar outcome; no cross-timing exact schedule/hashes required. Native processes normal exit, cleanup/reaped, no signals/FIFO. No additional physical input after frame588.

## Return packet
HEAD, 168-test transcript, pins, fixture JSON/hash/exit, each lane stdout/exits and individual + combined verifier output. Include each allowlisted seed/final scenario, manifest/environment, inputs/result/report/process, telemetry CSV/report/events, decisions/adaptive-report, actual PNGs and ready markers. Report actual frame/decision/confirmation counts, visual notes and archive SHA256. Counts variable, no exact total required. Exclude ROM/save/ELF/native binaries/generated Lua/FIFO/runtime and personal absolute paths. On first failure preserve partial evidence and stop. No gameplay/native adapter/main edits. Next integrate adaptive settling into larger industrial objective and introduce bounded route choices; no claim of general autonomy, layout variation, adversarial OS isolation, active raid/research/battery/persistence, balance or FPS/audio.
