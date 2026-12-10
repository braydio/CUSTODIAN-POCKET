# PT3A.2 — Earlier campaign bootstrap and solar settling

## Parent
[PT3A.1 acceptance](evidence/PT3A1_ACCEPTANCE.json): independently verified 258-member native pair archive SHA256 eb57fe78dbdf8826546b0e76d772c7b1314e8af6c30feb1f40a1adb60b5574cb. Both continuous runs, 172 PNGs, 6852 inputs, 6854 scalar/tile observations each in aggregate, 50 ready markers, complete protocol transcripts, exact transfer reference and 25 recomputed visual decisions passed. Automatic storage delivery 2 -> 6 during 900 neutral frames. Fixed route, not general industrial planning.

## Objective
Reduce scripted setup from 816 frames to the five-step, 490-frame world-entry seed. From there, conditional visual commands approach the known scrap site, gather, open construction catalogue, select Power and Solar, move the cursor up twice, place, and confirm visible construction and electrical generation. The approach direction and route are known, not independently discovered. Each command is authorized by the current screenshot and previously issued history. Inventory, category/item, Ready, salvage/gather prompt, solar tool, unique cursor outline, site validity and displayed power are bounded visible UI regions. Unsupported observations abort without retry. No diagnostic fields in policy, arbitrary inputs, memory writes, external network, saves or native adapter changes. Same accepted FIFO/supervisor; one disposable session; 648 replay frames, 660 boot, nine decisions, 30s wall, 10s stall, five-second send deadline.

The accepted early route had short solar release and later B/R inputs while topology reconstruction was still underway. PT3A.2 deliberately separates this early operation from the later full production-line objective: after solar press at frames 583–588, append 60 neutral frames, then confirm visible 8 scrap/6 stone, power display 0/4, same cursor and now-invalid occupied site. No next catalogue input. Retrospective oracle requires single harvest and single placement debit, no earlier infrastructure, first greater tick after debit with correct settled aggregates (active_count 1, power_gen 4, used/demand 0, store 0), and retained final state. The 588-frame prefix is exactly compared with accepted PT2A.2, including 589 scalar rows and first 21 PNGs; the new suffix is evaluated independently rather than given a predetermined final image hash. Native reference dates/frames 518 harvest, 585 debit, 617 first later tick are predeclared strict regression targets. No claim of exact new suffix parity with the old route, per-cell placement verification or general site search.

## Preflight
[evidence/PT3A2_PREFLIGHT.json](evidence/PT3A2_PREFLIGHT.json) pins four locally executed Git blobs. Six new isolated tests pass (0.004s) with minimal pt1 HERE/sha shim. Offline fixture reproduces nine decisions twice byte-identically. Terminal screenshot exemplar is real reference frame 624 (026_category_factory.png), NOT a native frame 648 capture; actual reference scalar oracle uses rows through 626. Actual Lua 5.4 generated dense replay with real FIFO/controller and mock emulator completed 648 frames, 649 aligned scalar rows, 22 exemplar images, expected input masks and decisions, STOP and neutral keys. Mock scalar values zero, not native evidence. Full 147-test suite and new native final observation remain pending.

## Local gates
Use isolated playtesting checkout and unchanged Python/Pillow:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 147/147 (141+6). Stop on failure.

```sh
PARENT="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_bootstrap.py "$PARENT" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
```
Expected BOOTSTRAP_FIXTURE_VALID, exit 0, native_executed=false, stdout SHA256 ecaca4e81839f803cbb7b7d4620b9b2e6a02eefce45df6c67e5ae71aa9e87dfd.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" tools/playtest/scenarios/rc35e-first-transfer.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Pinned runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d, actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83, ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1, validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0, PARENT 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971, source route c2fe630b33ee90b3e231d9ed230c05e359390f0250c341ee36b25f9a2e774a0b. Protocol 2 mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild.

### Native A
```sh
python3 tools/playtest/bootstrap_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/A"
echo "bootstrap A exit=$?"
python3 tools/playtest/verify_bootstrap.py "$PARENT" --output-root "$OUT" --trial A
echo "reference exit=$?"
```
Expected SOLAR_BOOTSTRAP_VALID and BOOTSTRAP_REFERENCE_MATCHED, exit 0. One continuous session, 648 replay frames (origin 660/final 1307), 46 heartbeats, 22 PNGs, 649 scalar rows, 21 action windows, nine markers. Decisions: 490 APPROACH, 510 HARVEST, 522 OPEN, 534 POWER, 546 SELECT_SOLAR, 558 UP, 570 UP, 582 PLACE, 648 STOP. Actual final image must satisfy fresh visual guards, no required hash against older exemplar. Compare exact prefix through 588; after that all neutral input. Expected harvest frame 518, solar debit 585, settled 617, final 8 scrap/6 stone, mode 2, active_count 1, generation 4, demand/used/store 0. Visually inspect all nine decision captures, particularly the new final frame. If first gate fails, preserve evidence and stop; no blind retry or local timing adjustment.

### Native B
Only after A and visual/reference gate pass:
```sh
python3 tools/playtest/bootstrap_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/B"
echo "bootstrap B exit=$?"
python3 tools/playtest/verify_bootstrap.py "$PARENT" --output-root "$OUT"
echo "pair exit=$?"
sha256sum "$ROM"
git status --short
```
Expected SOLAR_BOOTSTRAP_VALID and BOOTSTRAP_PAIR_MATCHED, exit 0. Entire new A/B traces, decisions/reports/events and PNG hashes identical; each child normal exit, cleanup/reaped, no signals, FIFO absent.

## Return packet
HEAD, 147-test transcript, pinned fingerprints, fixture JSON/hash/exit, native A/B stdout/exits, reference and pair outputs. Allowlisted seed/final scenario, manifest/environment, inputs/result/report/process, telemetry CSV/report, events, decisions/bootstrap-report, nine ready markers and 22 PNGs per run. Visual review notes, ZIP SHA256, no ROM/save/ELF/native binaries/generated Lua/FIFO/runtime/personal paths. Two successful sessions: 1296 input records, 1298 scalar rows, 44 PNGs and 18 markers. If failure, return first partial packet only. Next broaden early bootstrap to powered extraction, then join with PT3A.1 using settled visual boundaries and introduce genuinely varied starts. No claim of general autonomy, layout robustness, active raid, research/battery, persistence, performance or OS policy isolation; no gameplay/main changes or mandatory CI.
