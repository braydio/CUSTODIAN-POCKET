# PT1.2B.1 — headless adapter bring-up

## Disposition
PT1.1 ACCEPTED for native relative input and sampled visual boundary repeatability; PT1.2A ACCEPTED for owner-reported offline tests/runtime discovery. See evidence/PT1_1B_ACCEPTANCE.json for independent review of uploaded ZIP, SHA-256 e4cc4fc82426e6524c2d0886a9597190b79376b968d9ba857518fa3629490edc. Not proof of whole-state determinism, FPS, audio, persistence, game balance or release acceptance. No raw archive added to repo. The RC34C.3 title shows Flash unavailable; defer diagnosis to persistence lane. Held B produces heavy attack, not a quantitative light-punch timing test.

PT1.2B.1 candidate: locally built mGBA core with Lua and PNG, reuses generated PT1 script and evidence schema. CMake selects upstream 0.10.5 tag, requires clean tracked source, records resolved commit, uses same core compile definitions; no GUI or global install. Python wrapper creates a new disposable ROM copy and isolated HOME/XDG per execution, verifies input SHA/size/header, requires runner version and SHA, limits frames, 180s wall clock, 64KiB combined output. No persistent save backing or external BIOS. No claims of actual compilation, native execution, hard-kill cleanup or full milestone acceptance. Subsequent PT1.2B.2 will harden cancellation, watchdog/heartbeat, config and save isolation, failure categories and reproducible build distribution based on this result.

## Owner local steps
From the clean isolated playtesting checkout:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected unchanged 16 Python tests. Keep any untracked prior evidence.

Build a dedicated local adapter; no changes to system mGBA. Requires Git, CMake, C/C++ compiler, Lua development headers/library, libpng and zlib development packages. Do not install packages globally as part of this instruction; report missing dependencies or CMake failures. Use an unused external source/build directory (not gameplay repo); upstream reference https://github.com/mgba-emu/mgba/tree/0.10.5.
```sh
SRC="$HOME/Projects/mgba-pt1-0.10.5"
BUILD="$HOME/Projects/mgba-pt1-build"
git clone --branch 0.10.5 --depth 1 https://github.com/mgba-emu/mgba.git "$SRC"
git -C "$SRC" rev-parse HEAD
cmake -S tools/playtest/headless -B "$BUILD" -DMGBA_SOURCE="$SRC" -DCMAKE_BUILD_TYPE=Release
cmake --build "$BUILD" --target pt1-headless -j2
"$BUILD/pt1-headless" --version
sha256sum "$BUILD/pt1-headless"
```
If SRC already exists, verify clean and pinned to tag rather than overwriting it. Record resolved source commit, build config/compiler/dependency versions and full output/exit on failure. CMake candidate reviewed against 0.10.5 headers; not built here. Stop if compilation fails, return exact errors. Do not improvise source patches or install global packages.

Run two fresh RC34C.3 headless smoke tests using the same ROM and scenario as PT1.1:
```sh
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc34c3.gba"
RUNNER="$BUILD/pt1-headless"
sha256sum "$ROM"
for trial in A B; do
  python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation tools/playtest/baselines/rc34c3.validation.json --scenario tools/playtest/scenarios/rc34c3-gameplay-smoke.json
  echo "run $trial exit=$?"
done
```
Expected 611 recorded frames and 13 PNGs each; fixed 180 boot frames before Lua, actual initial screen must be inspected. If boot does not reach title or replay does not reach gameplay, report actual screenshots and outputs; do not mark passed. Do not compare Qt with headless as equivalent environments. If both valid, use actual run dirs A and B with compare_runs.py; strict mode should also match if fixed boot gives identical frame origins. Preserve both JSON outputs. No state determinism claimed. Keep original ROM SHA unchanged.

Deliberately insufficient frame budget on a separate disposable run:
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation tools/playtest/baselines/rc34c3.validation.json --scenario tools/playtest/scenarios/rc34c3-gameplay-smoke.json --budget 30
echo "short budget exit=$?"
```
Expected nonzero wrapper exit, incomplete report, no replay-complete claim, process terminates. This exercises bounded early exit, not hard-kill/OS cleanup or all native error callbacks. No direct runner invocation with arbitrary scripts; generated Lua only. No active personal save. If any unexpected result, preserve raw outputs and stop rather than repeatedly rerun. The user has already authorized scoped local testing.

## Return packet
Commit, 16-test output/exit, upstream commit/compiler/CMake/dependency provenance, build output/exit, version and binary SHA, two full run evidence packets (manifest/env/CSV/result/report/runner-report/PNG), comparison JSON/exit, shortened-run report and exit, initial and world screenshots visual assessment, reference ROM before/after hash. Exclude ROMs, save files, BIOS, executables, local paths where unnecessary. If build blocked, return exact first failure and do not run emulator. Next: PT1.2B.2 based on native adapter results; PT1.3 current release intake follows robust runner. No gameplay changes or main merge.
