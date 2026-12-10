# PT3A.4 — Integrated world-entry production objective

## Correction 1 — required before native trials
The first owner offline gate at 16b3c70 failed with 158 pass/one error. See [failure and correction record](evidence/PT3A4_CORRECTION_1.json). Reproduced locally: the new optional schema_path=SCHEMA captured the default at definition time, ignoring the original test's temporary schema override. Resolve None to SCHEMA at call time for all three entry points. Explicit schema selection, route fingerprints and validation rules remain unchanged. Two regression tests added; 26 focused tests passed including the original failing test; original PT2A.3 default-path inspection reproduces exact tile report; joined fixture byte-identical; full 3642-frame Lua/FIFO mock rerun passed. Full 161-test suite and fresh native pair remain pending. No fixture or native trial was executed by the owner at the failed revision. Original preflight below remains historical.

## Parent disposition
[PT3A.3 acceptance](evidence/PT3A3_ACCEPTANCE.json) records the exact 136-member native pair archive SHA256 b45f790781537d131e643bb7836310c3e66fbd913bccf1525ef07d6753c9ce4a. Independently verified both complete protocol transcripts, recomputed scalar and event reports, 1968 input records, 1970 scalar samples, 72 decoded/hash-verified PNGs, 32 ready markers and EXTRACTOR_PAIR_MATCHED. 153 tests in 7.447s. Exact solar prefix; extractor debit 890, first later tick 922, final 3 scrap/3 stone, active2, generation4, usage/demand2, store0. Native aggregate/visible construction accepted, not native anchor proof.

## Objective and implementation
Join the accepted PT3A.3 early bootstrap and PT3A.1 production policy into one continuous disposable native session from the five-step 490-frame world-entry seed. Preserve exact accepted 984-frame input/scalar/image prefix. At the settled Extractor tool, authorize B only after the existing terminal extractor guard passes; verify Factory/Extractor and continue the already accepted Storage and two-belt production policy. The new joined schedule is 84 action windows / 3642 frames, 40 conditional command groups and 41 decision-ready boundaries. Known route and timing, not arbitrary planning or site discovery. Each later chunk is appended to the Lua schedule only after the current screen and own issued history authorize it; unsupported observations ABORT. No hidden diagnostic values in policy. Final visible extractor output may be empty or one (host feasibility observed empty); other final guards unchanged. This is a narrow display variation, not inference of hidden storage quantity. Independent raw tile evaluator determines delivery, not the policy. Same runner, no save, one supervised child, 660 boot, 60s wall/10s stall/5s send deadline, private FIFO cleanup. No gameplay, native adapter or main changes.

New joined scenario SHA256 335b158ea5b68b545cdc10711649c2fb61b1ad234e46067924d411a0082a3577 and joined tile schema SHA256 a1f55fac77055fceb27f8eb97ad8c1c02018336e39c0f6c5370d824a629cc0a7 explicitly bind the existing five calibrated cells and raw arrays to the new route. tile_observation gains an optional explicit schema path; default and old scenario/schema remain unchanged. Exact joined schema identity is checked at installation and verification. Diagnostic evaluation checks retained solar (34,94), extractor (32,94), storage (30,94), west (32,93), south (31,93) anchor kinds, single construction debits and first later tick per construction, powered extractor, unflagged raw cargo on both belts, storage initially empty before completing the line and positive monotonic capped stock increase during 900 neutral frames. Final normal mode, carry2/1, active5, generation4/used2/demand2. No exact conservation/atomicity claim. Final stock and cargo observation counts not predeclared exact; host and old reference both stock2->6, but native timing changed. No post-984 PNG hash prediction. Full new A/B streams must match.

## Preflight
[Record](evidence/PT3A4_PREFLIGHT.json) pins seven exact tested Git blobs. Six new unit tests pass; 18 focused tests pass including previous solar/extractor suites. Minimal pt1 HERE/sha shim, not full suite. Offline fixture uses accepted extractor prefix and older transfer suffix screenshots, recomputes the older tile outcome and all 41 visual decisions, twice byte-identical. Separate temporary HOST build includes exact RC35E source and uses legal update masks nominally one simulation update per two replay frames, renders with camera snap/RGB expansion. Host reaches five structures, carry2/1, power4/2 and stock2->6, terminal extractor output empty rather than one. Actual generated Lua 5.4 combined scalar/tile replay and real FIFO/Python controller complete 3642 mock frames, 3643 aligned scalar/tile samples, 85 archived/host-rendered screenshot exemplars (intermediate suffix captures reuse next host boundary), exact intended masks/decision log, neutral STOP/callback removal. Mock values zero, not native evidence. Production launch and full 159-test suite pending.

## Local execution
From isolated playtesting checkout with unchanged Python/Pillow:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 161/161 (153+6+2 correction regressions). Stop on failure.

```sh
PARENT="$HOME/Downloads/PT3A3-powered-extractor-evidence.zip"
TRANSFER="$HOME/Downloads/PT2A3-first-conveyor-transfer-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_joined.py "$PARENT" "$TRANSFER" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
```
Expected JOINED_FIXTURE_VALID, native_executed=false, 41 decisions, exit 0; stdout SHA256 5211c9d67ba8cb441bd6e2d6cf65b4d96752a08ec5d4c03fffb589f69ff396eb. Old reference stock2->6 and cargo357/89, not new native targets.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" "$TRANSFER" tools/playtest/scenarios/rc35e-joined-transfer.json tools/playtest/telemetry/rc35e.joined-transfer.schema.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Pinned runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0; PARENT b45f790781537d131e643bb7836310c3e66fbd913bccf1525ef07d6753c9ce4a; TRANSFER 034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280. Scenario/schema hashes above. Protocol 2 mGBA0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild. Stop on mismatch.

### Trial A
```sh
python3 tools/playtest/joined_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/A"
echo "joined A exit=$?"
python3 tools/playtest/verify_joined.py "$PARENT" "$TRANSFER" --output-root "$OUT" --trial A
echo "reference exit=$?"
```
Expected JOINED_INDUSTRY_VALID and JOINED_REFERENCE_MATCHED, exit 0. One continuous native session, 3642 replay frames (origin660/final absolute4301), 146 heartbeats, 3643 scalar and tile rows, 85 PNGs, 84 windows and 41 markers. First 984 frames exact accepted extractor prefix; new suffix independently evaluated. Decision sequence through frame984 is accepted extractor policy except terminal STOP replaced by REOPEN_FACTORY. New boundaries:
```text
984 REOPEN_FACTORY; 1032 RIGHT; 1080 SELECT; 1128 LEFT;
1152 LEFT; 1176 PLACE; 1284 EXIT; 1332 WAIT_OUTPUT;
1932 FACE; 1944 COLLECT; 2046 OPEN; 2094 BELTS;
2142 WEST; 2190 SELECT_WEST; 2238 UP; 2262 UP; 2286 LEFT;
2310 PLACE_WEST; 2418 REOPEN; 2466 SOUTH; 2514 SELECT_SOUTH;
2562 LEFT; 2586 PLACE_SOUTH; 2694 EXIT; 2742 WAIT_TRANSFER;
3642 STOP.
```
Solar/Extractor debits and first subsequent ticks exactly match accepted prefix, new Storage/belt debit and settle frames recorded as observed. Inspect all 41 decision screenshots, including construction and final line. Require actual positive delivery during 2742–3642 idle, raw cargo on both belts and correct retained anchors. No exact new stock/cargo counts expected. Stop at first failure, preserve partial packet, no local timing/guard changes or retry.

### Trial B
Only after all A gates pass:
```sh
python3 tools/playtest/joined_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/B"
echo "joined B exit=$?"
python3 tools/playtest/verify_joined.py "$PARENT" "$TRANSFER" --output-root "$OUT"
echo "pair exit=$?"
sha256sum "$ROM"
git status --short
```
Expected JOINED_INDUSTRY_VALID and JOINED_PAIR_MATCHED, exit 0. Both complete protocol transcripts validated, normal exit/cleanup/reaping, no signals, FIFO absent; entire A/B scalar/tile/input/decision/report/event/schedule streams and PNG hashes match. Recomputed scalar/event and tile reports.

## Return packet
HEAD, 161-test transcript, pinned fingerprints, fixture JSON/hash/exit, A/B stdout/exits, reference and pair outputs. Allowlisted seed/final scenario, manifest/environment, inputs/result/report/process, telemetry CSV/report, tiles CSV/report, events, decisions/joined-report, 41 ready markers and 85 PNGs per run, visual notes and ZIP SHA256. Two successes total 7284 input records, 7286 scalar rows, 7286 tile rows, 170 PNGs, 82 markers. Exclude ROM/save/ELF/native binaries/generated Lua/FIFO/runtime and local personal paths. First failure only if any. Next introduce controlled timing variation and observation-driven recovery/route choices, then broader industrial/defense objectives. Not general autonomy, held-out layout robustness, policy process isolation, battery/research, active raids, persistence, balance, audio/FPS or exact conservation acceptance.
