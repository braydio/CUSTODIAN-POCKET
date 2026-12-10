# PT3A.1 — Continuous production-line objective

## Parent acceptance
[PT2C.5 acceptance](evidence/PT2C5_ACCEPTANCE.json): independently verified 187-member archive SHA256 c04c257803bad2ae61ecaf6e7dcff7fe7d3e88cc0992385d4eb6edf84953f2f9, 137 decoded/hash-matched PNGs, 2952 inputs, 2955 scalar rows, 13 markers. A/B actual placement accepted, debit 964, first greater tick 997. F intentional withheld response accepted separately: STALL_TIMEOUT, last progress replay 810, SIGTERM/SIGKILL, return -9, reaped, exact 816-frame parent prefix, no graceful cleanup. PT2C closed within tested scope.

## Objective and boundary
Build Storage, exit build mode, wait for powered extraction, face and collect from the extractor, reopen catalogue, select and place west and south conveyors, leave build mode, wait for passive transfer. One continuous native session; accepted 38-step/816-frame setup still scripted (world entry, harvesting, solar, extractor, initial Factory menu). The remaining 47 input windows are grouped into 24 fixed bounded command groups. Each group is conditionally authorized by fresh visible observations and prior issued history; terminal STOP after the 25th decision. Known route and pacing are deliberately fixed for this first objective gate. This is a visual state machine with guarded route chunks, not learned planning, arbitrary layout discovery or a campaign solved from scratch. Unexpected/unknown feature, missing movement or invalid/unaffordable placement aborts without a blind retry. No arbitrary masks, memory writes, or new gameplay source. Same runner, existing supervisor, private local FIFO and one no-save disposable session. Bounds: 3426 replay frames, 660 boot, 25 decisions, 60s wall, 10s stall, 5s send deadline. Existing accepted modules unchanged.

New industry_policy.py uses placement_policy for Storage, then small visible UI crops for known inventory amounts, extractor output and interaction labels, Belt catalogue category/highlight/Ready, belt tool and valid/invalid prompt; unique 16x16 cursor outline and directional progress compared with previous observation. Final STOP requires normal HUD, visible extractor interaction/output and unchanged carried inventory. Storage quantity is **not** visible from that position; never input to policy. Separate read-only tile and scalar outcome verifier confirms actual retained structures, material debits and first-later-tick cache checks, observed raw cargo on both conveyors, and stock accumulation during the 900-frame idle window. Reuses exact PT2A.3 scenario identity and fixed-cell schema. Route chunk labels retain accepted reference labels, but only the initial seed is loaded into emulator schedule; each later chunk appended after screen-gated authorization. No runtime use of archived reference images for decisions. Reference and post-run diagnostic comparison are evaluation only.

## Preflight
[PT3A1_PREFLIGHT.json](evidence/PT3A1_PREFLIGHT.json) pins four locally tested Git blobs. Six isolated tests passed (0.030s), all 25 archive decision boundaries and tile outcome reproduced twice byte-identically. Actual Lua 5.4 generated combined scalar/tile replay engine with mock emulator, real FIFO/Python controller passed all 3426 mock frames, 3427 scalar labels, 86 archived captures and exact accepted input CSV/decision log; mock reads zero, no native acceptance. Copied output-full crop digest corrected during commit verification; final blobs match executed local files. Production launch, complete 141-test suite and fresh native pair pending.

## Local gates
In isolated playtesting checkout, existing Python/Pillow:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 141/141 (135+6); stop on failure.

```sh
PARENT="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
TRANSFER="$HOME/Downloads/PT2A3-first-conveyor-transfer-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_industry.py "$TRANSFER" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
```
Expected INDUSTRY_FIXTURE_VALID, exit 0, native_executed=false, stdout SHA256 da8d1ad0a4339dadbcd1dba4af3691ce23e046020f359abbf2fe4eb7359677ca. Exact archive TRANSFER SHA256 034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280; scenario c2fe630b33ee90b3e231d9ed230c05e359390f0250c341ee36b25f9a2e774a0b. Stop on mismatch.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" "$TRANSFER" tools/playtest/scenarios/rc35e-first-transfer.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Verify actual linked core, not merely a candidate library. Runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d, core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83, ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1, validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0, PARENT 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971. Protocol 2 mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild needed.

### Trial A
```sh
python3 tools/playtest/industry_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/A"
echo "industry A exit=$?"
python3 tools/playtest/verify_industry.py "$TRANSFER" --output-root "$OUT" --trial A
echo "reference exit=$?"
```
Expected INDUSTRIAL_OBJECTIVE_VALID and INDUSTRY_REFERENCE_MATCHED, both exit 0. One native session, 3426 replay frames, origin 660/final absolute 4085, 139 heartbeats, 86 PNGs, 3427 scalar and 3427 fixed-cell samples, 85 action windows and 25 decision-ready markers. Accepted reference exact raw CSV and screenshot hashes, equivalent JSON reports/events, identical visual decisions and outcome. Inspect decision captures for initial factory/Storage, both belt directional selections, cursor movement, materials/placement and completed line. Expected command and relative boundary sequence:
```text
816 RIGHT; 864 SELECT; 912 LEFT; 936 LEFT; 960 PLACE;
1068 EXIT; 1116 WAIT_OUTPUT; 1716 FACE; 1728 COLLECT; 1830 OPEN;
1878 BELTS; 1926 WEST; 1974 SELECT_WEST; 2022 UP; 2046 UP; 2070 LEFT;
2094 PLACE_WEST; 2202 REOPEN; 2250 SOUTH; 2298 SELECT_SOUTH;
2346 LEFT; 2370 PLACE_SOUTH; 2478 EXIT; 2526 WAIT_TRANSFER; 3426 STOP.
```
Expect final carry 2 scrap/1 stone, normal mode, active_count 5, store 1, power gen4/used2/demand2. Tile report TRANSFER_SEMANTICS_VALID; west/south unflagged cargo 357/89 samples; storage 2 to 6 during final 900 neutral frames. No manual collection during final wait. Exact match is required for this regression gate; any unexpected observation, deviation or failed oracle: stop, retain first partial evidence, no local policy edits or B retry.

### Trial B
Only after A and reference/visual gates pass:
```sh
python3 tools/playtest/industry_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/B"
echo "industry B exit=$?"
python3 tools/playtest/verify_industry.py "$TRANSFER" --output-root "$OUT"
echo "pair exit=$?"
sha256sum "$ROM"
git status --short
```
Expected INDUSTRIAL_OBJECTIVE_VALID and INDUSTRY_PAIR_MATCHED, both exit 0. Both processes normal exit, cleanup, reaped, no signals, FIFO absent. Pair matches decisions, industry-report, final scenario, all scalar/tile/inputs/events/report streams and screenshot hashes. No all-state or performance claim.

## Return packet
HEAD, 141-test transcript, pinned fingerprints, fixture JSON/hash/exit, A/B stdout/exits, reference and pair outputs, allowlisted seed/final scenario, manifest/environment, inputs/result/report/process, telemetry CSV/report, tiles CSV/report, events, decisions/industry-report, 25 ready markers and 86 PNGs each. Visual review notes. Successful pair totals 6852 input records, 6854 scalar rows, 6854 tile rows, 172 PNGs, 50 markers. ZIP SHA256; exclude ROM/save/native binaries/ELF/generated Lua/FIFO/runtime and personal paths in log copies. First failure only if any. After acceptance, reduce scripted seed and broaden recognition/navigation under held-out layout/timing conditions, rather than infer autonomy from this fixed-route acceptance. Additional industrial chains, batteries/research, active raid/defense, policy isolation and general planning remain separate milestones. No gameplay/main edits or mandatory CI.
