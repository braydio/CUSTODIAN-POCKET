# PT1.2B.2B — disposable flash backing and native watchdog fault

## Hotfix handoff (2026-12-10)
Original handoff febf087 blocked before execute() due to argparse attribute mismatch. See [failure record](evidence/PT1_2B2B_INITIAL_FAILURE.json). Verified archive, 31 passing tests and recorded runner fingerprints; no native replay or ROM validation occurred. Fix forwards parsed arguments by explicit keyword and uses suspend_after_frames. Five added CLI tests exercise default, blank/cold-copy, suspension, cancellation/budget and actual subprocess refusal. Fetch corrected branch and run all 36 tests. The native build is unchanged: reuse the already compiled runner SHA-256 88c47c3e57e96caa8ef36455ffadfb1164c4961b1a10a93eda269bf8ab14a205 and libmgba SHA-256 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83 if they still match; no rebuild needed. Resume below at no-save smoke, then save, cold-load and hard-kill in the original order. Original acceptance gates unchanged. No native claims until actual evidence. Preserve the initial failure record.

## Parent and scope
PT1.2B.2A accepted from independently verified attached evidence; see evidence/PT1_2B2A_ACCEPTANCE.json. Two identical 611-frame headless runs with 29 heartbeats, clean process exit, explicit 30-frame budget rejection and graceful cancellation at 61/12000. All four archived ROM copies hash to the exact historical control. Unlike its README, the archive included ROMs and personal paths; use an allowlist when packaging next evidence. No raw archive/binaries committed.

This slice establishes actual cartridge flash hardware configuration and isolated persistent backing, plus a controlled native watchdog escalation. It does not patch CUSTODIAN, change main, use live saves, or claim full persistence integrity. The existing no-save replay remains the default. The title in prior runs showed Flash unavailable: the exact cause is not proven. mGBA 0.10.5 defaults flash detection to FLASH512; the adapter now explicitly selects FLASH1M and a run-local 128 KiB backing file for the pinned RC34C.3 control only. See upstream pinned source src/core/core.c (mCoreLoadSaveFile), src/gba/savedata.c (GBASavedataForceType). This is a cartridge hardware configuration, not an injected gameplay state change.

- --flash-fixture creates a fresh erased 131072-byte file named fixture.sav (all 0xFF). Native code refuses nonregular, linked or wrong-sized backing files; loads only that fixed run-local name; configures FLASH1M before the first boot frame; checks geometry and emits PT1_FLASH1M ready. Existing no-save mode does not receive this flag.
- --resume-from accepts only a prior managed completed flash run directory with matching control ROM, valid reported final hash, nonblank data and regular single-link file. The new run copies the fixture into its own file; it never opens the previous file for writing. Report records initial/final hashes, bytes changed from erased and previous fixture unchanged. No arbitrary .sav argument or personal save import. This assumes trusted local run directories, not adversarial filesystem sandboxing.
- The blank fixture hash is now initial_save_sha256 (non-null); the old comparator deliberately refuses save-based fixtures. No alteration to accepted fresh no-save repeatability contract.
- --suspend-after-frames is an opt-in diagnostic, mutually exclusive with cancellation, that sends SIGSTOP to the supervisor's own newly launched process group at the first qualifying replay heartbeat. Ordinary stall watchdog then sends SIGTERM and escalates to SIGKILL. It does not suspend a live personal emulator. The partial trace may end before actual stopped frame; no cleanup marker is expected after hard kill. This is an injected stall, not proof of recovery from a naturally occurring emulator crash. Do not inject a stall during an actual save transaction in this slice.
- Save scenario extends the accepted control sequence with Start → L (documented RC34C.3 root quick-save) and a wait for completion. Cold-load scenario uses A on the expected default Continue selection; must visually verify actual selection and world entry, not blindly assume success. If Continue is not selected or title remains Flash unavailable, stop and return evidence; don't attempt to manufacture passing data. Format/schema, bank CRC, migration, corruption and interrupted-write recovery remain separate PT3D tests.

## Local acceptance
Fetch in the isolated playtesting clone, preserve all prior work, then:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 36 tests (31 prior plus five launcher CLI tests). New CLI tests not executed by orchestrator. Stop on error and report exact failure.

Rebuild the existing pinned source and build directories:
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
Native API inspected against pinned upstream source, compile/run pending. No dependency installs or system emulator modifications. If build fails, stop.

Set known control and scenario paths:
```sh
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc34c3.gba"
VAL=tools/playtest/baselines/rc34c3.validation.json
SMOKE=tools/playtest/scenarios/rc34c3-gameplay-smoke.json
SAVE=tools/playtest/scenarios/rc34c3-flash-save.json
LOAD=tools/playtest/scenarios/rc34c3-flash-cold-load.json
LONG=tools/playtest/scenarios/pt1-supervision-long-idle.json
sha256sum "$ROM"
```
Run a fresh no-save smoke (611 frames/13 PNGs, no fixture.sav). Compare the checkpoint hashes to prior accepted no-save A from PT1.2B.2A manually or via report.json; comparator will correctly refuse different runner identity. This is a visual regression check, not same-environment comparison.

```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SMOKE"
echo "no-save exit=$?"
```
Expected exit 0, COMPLETED, 29 heartbeats, no flash fixture metadata beyond null.

Run blank flash save:
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SAVE" --flash-fixture
echo "blank-save exit=$?"
```
Expected 971 replay frames/17 PNGs, ready true, initial hash of all FF, valid_size true, changed true, non_erased_bytes > 0, source_unchanged true, cleanup and reaping, reference ROM unchanged. Check actual title indicates flash available (or no unavailable message), world entry, command root and save success message. Save shortcut may be release-dependent; if screenshot or changed bytes don't establish successful save, return actual evidence and do not proceed to cold-load. A wrapper COMPLETED verdict only certifies replay evidence; persistence_acceptance remains NOT_ASSESSED.

Set PRIOR to the actual printed successful flash-save run directory:
```sh
PRIOR="/path/to/actual/pt1-run"
sha256sum "$PRIOR/fixture.sav"
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$LOAD" --flash-fixture --resume-from "$PRIOR"
echo "cold-load exit=$?"
sha256sum "$PRIOR/fixture.sav"
```
Expected 380 replay frames/4 PNGs, flash ready, initial hash equals prior final, prior unchanged, no-save reference ROM unchanged; actual Continue selected on initial/title checkpoint, A accepted, world entry consistent with saved location/state as visible. New process and new file prove a cold-copy load, not emulator savestate. No new save requested; if copy bytes change, document actual behavior rather than assume corruption. No schema/CRC or full state equivalence claim. If source refusal or failure, preserve output.

Finally exercise native hard kill on fresh blank fixture, idle at title, not during save:
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$LONG" --flash-fixture --suspend-after-frames 60 --stall-seconds 1
echo "suspended diagnostic exit=$?"
sha256sum "$ROM"
```
Expected wrapper exit 1, STALL_TIMEOUT, SIGSTOP/SIGTERM/SIGKILL, child returncode -9, reaped true, cleanup marker false, no complete result; ready true and fixture still valid size; trace partial, actual stopped frame can exceed threshold. Inspect partial evidence, check blank fixture remains erased, prior source fixture unchanged, and original ROM before/after unchanged. No active save writes were intended; does not test write atomicity. Do not force acceptance if an unexpected outcome occurs.

## Evidence handoff
Return HEAD, 36-test output/exit, rebuild output/version/executable and linked core fingerprints, reference ROM before/after hash. For each run: manifest.json, environment.json, inputs.csv, result.txt if present, report.json, runner-report.json, raw checkpoint PNGs; for cold-load include prior initial/final hash and before/after source hash. Report actual visual save message, Continue selection, loaded position/visible resources, watchdog outcome. No ROMs, .sav files, BIOS, executables, generated run.lua (contains local path) or .runtime. Use a staging folder and explicitly copy allowlisted filenames; redact paths in log copies. Check zip listing and SHA-256 before attaching. Do not modify originals. If any gate fails, stop at that gate and return evidence.

After acceptance: close PT1.2B bounded runtime/fixture support, advance PT1.3 to current candidate intake and first version-bound telemetry contract. Persistence schema/CRC, migration, interrupted-write tests, audio/FPS and gameplay acceptance remain future gates. No gameplay development dependencies.
