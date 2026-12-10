# PT3A.3 — Continuous solar-to-powered-extractor bootstrap

## Parent
[PT3A.2 acceptance](evidence/PT3A2_ACCEPTANCE.json): exact 94-member archive SHA256 86f3b6de9436c9dbbdae252556318027b147763b2a1f55dd340ced9aa4d14ce7; 147/147 tests (8.055s), 1296 input records, 1298 scalar samples, 44 decoded/hash-matched PNGs, 18 markers. Independently reran bootstrap pair verifier, both protocol transcripts, scalar reports and derived events. New frame-648 PNG identical in both runs; solar harvest 518, debit 585, first later tick 617; 8 scrap/6 stone, generation 4. Accepted native neutral settling suffix.

## Objective and scope
Preserve the complete accepted PT3A.2 648-frame prefix while continuing in the same native session to a powered extractor. Scripted setup still five steps/490 frames, followed by screen-gated commands. At the completed solar tool, reopen Power catalogue, explicitly verify Power/Solar/Ready, navigate through Belts/North/Ready and Factory/Extractor/Ready, select Extractor, observe two leftward cursor movements, require valid site before placement, then wait 90 neutral frames and require visible 3 scrap/3 stone, displayed allocated/generation 2/4, occupied invalid site and unchanged cursor. Fixed route, bounded current visual regions and issued history only; no generic planner, retry or diagnostic values supplied to policy. New suffix uses 18 held/30 neutral for catalogue commands, 6 held/18 neutral for cursor moves, 6 held/90 neutral for placement. One supervised native child, 660 boot frames, 984 replay frames maximum, 16 decision requests, wall 30s/stall 10s/send deadline 5s. Same accepted runner, no persistent save or native adapter changes.

Independent post-run oracle requires exact entire 648-frame accepted prefix (648 inputs, 649 samples, 22 PNG hashes), single new inventory debit in frames 889–900 (press and immediate release), 3/3 thereafter, unchanged prior infrastructure until debit, then first subsequent simulation tick with active_count 2, gen4, used/demand2, store0, mode2 retained through end. New suffix exact debit/tick frames and PNG hashes not predicted. Whole new A/B streams must match. No fixed-cell memory extension in this milestone: the native claim is sampled aggregate and visible construction, not exact anchor proof.

## Preflight
[Record](evidence/PT3A3_PREFLIGHT.json): four exact new Git blobs, six isolated unit tests passed (0.005s, minimal pt1 HERE/sha shim). Offline fixture twice byte-identical; 16 visual decisions from accepted bootstrap/economy/transfer captures and one clearly labeled synthetic Factory/Ready crop example. No full new native screenshot asserted. Separately compiled temporary HOST wrapper against exact RC35E game.c, legal update masks nominally one simulation update per two replay frames, host rendered UI with camera snap and native RGB expansion. Seven new suffix host views passed actual recognizer. Host placed solar (34,94) and extractor (32,94), extractor kind12/power2, scrap3/stone3, active2, gen4/used2. No native timing claim. Actual generated Lua 5.4 with real FIFO/controller and mock emulator ran 984 frames, 985 aligned scalar samples, 36 archived/host screenshot exemplars (intermediate new captures reuse nearby host boundary), exact intended input masks/decision log, STOP and neutral keys. Mock scalar reads zero; not native evidence. Full 153-test suite and production native pair pending.

## Local execution
From isolated playtesting checkout, unchanged Python/Pillow:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 153/153 tests (147+6). Stop on failure.

```sh
BOOTSTRAP="$HOME/Downloads/PT3A2-solar-bootstrap-evidence.zip"
ECONOMY="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
TRANSFER="$HOME/Downloads/PT2A3-first-conveyor-transfer-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_extractor.py "$BOOTSTRAP" "$ECONOMY" "$TRANSFER" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
```
Expected EXTRACTOR_FIXTURE_VALID, exit 0, native_executed=false, synthetic_factory_ready=true, 16 decisions; stdout SHA256 3c2280412b71084bdc43bca00fa09160e7d0defc4500aefafd619e4926ca003f.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$BOOTSTRAP" "$ECONOMY" "$TRANSFER" tools/playtest/scenarios/rc35e-first-transfer.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Pinned runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d, actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83, ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1, validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0, BOOTSTRAP 86f3b6de9436c9dbbdae252556318027b147763b2a1f55dd340ced9aa4d14ce7, ECONOMY 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971, TRANSFER 034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280, source scenario c2fe630b33ee90b3e231d9ed230c05e359390f0250c341ee36b25f9a2e774a0b. Protocol 2 mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild.

### Native trial A
```sh
python3 tools/playtest/extractor_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$BOOTSTRAP" --output "$OUT/A"
echo "extractor A exit=$?"
python3 tools/playtest/verify_extractor.py "$BOOTSTRAP" "$ECONOMY" "$TRANSFER" --output-root "$OUT" --trial A
echo "reference exit=$?"
```
Expected EXTRACTOR_BOOTSTRAP_VALID and EXTRACTOR_REFERENCE_MATCHED, exit 0. One native session, 984 frames (origin 660/final absolute 1643), 57 heartbeats, 985 samples, 36 PNGs, 35 action windows, 16 markers. Decision frames 490/510/522/534/546/558/570/582/648/696/744/792/840/864/888/984: APPROACH/HARVEST/OPEN/POWER/SELECT_SOLAR/UP/UP/PLACE/REOPEN_POWER/BELTS/FACTORY/SELECT_EXTRACTOR/LEFT/LEFT/PLACE_EXTRACTOR/STOP. Exact accepted prefix through frame648, newly observed suffix (no required reference hash for these images). Inspect all 16 decision captures, especially actual Ready Factory and final powered extractor. Record actual debit and first subsequent tick. Final 3/3, active2, gen4, used/demand2, store0, mode2. Stop at first failure, preserve partial evidence, no local timing changes or retry.

### Native trial B
Only after A reference/visual gate passes:
```sh
python3 tools/playtest/extractor_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$BOOTSTRAP" --output "$OUT/B"
echo "extractor B exit=$?"
python3 tools/playtest/verify_extractor.py "$BOOTSTRAP" "$ECONOMY" "$TRANSFER" --output-root "$OUT"
echo "pair exit=$?"
sha256sum "$ROM"
git status --short
```
Expected EXTRACTOR_BOOTSTRAP_VALID and EXTRACTOR_PAIR_MATCHED, exit 0. Exact A/B input, scalar, reports/events, decisions, final schedule and PNG hashes; protocol validator checks both complete heartbeat transcripts, normal exit, cleanup/reaped, no signals, FIFO absent.

## Return packet
HEAD, 153-test transcript, pins, fixture JSON/hash/exit, A/B stdout/exits, reference and pair outputs. Allowlisted seed/final scenario, manifest/environment, inputs/result/report/process, telemetry CSV/report, events, decisions/extractor-report, 16 markers and 36 PNGs per run. Visual notes and ZIP hash. Successful pair: 1968 inputs, 1970 scalar samples, 72 PNGs and 32 markers. Exclude ROM/save/ELF/native binaries/generated Lua/FIFO/runtime and local personal paths. First failure only if any. Next join settled early construction with Storage and subsequent delivery, then introduce varied timing/starts instead of claiming general planning from fixed route. No gameplay/main edits, arbitrary layout discovery, OS policy isolation, active raid/research/battery, persistence, balance, audio or FPS acceptance.
