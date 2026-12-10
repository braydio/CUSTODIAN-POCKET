# PT2C.5 — Persistent Storage placement and withheld-response watchdog

## Parent
[PT2C.4 acceptance](evidence/PT2C4_ACCEPTANCE.json): independently verified 120-entry archive SHA256 1aa5a6099d60407ac2686c24a564d0ee0514205a684065b42e19cc0f4bf4c963, 86 PNGs, 1824 inputs, 1826 scalar observations, six markers, exact accepted parent and prior reference parity. Transcript 125/125 (7.388s). Both single-session selection trials accepted. No general policy isolation or full gameplay autonomy.

## Implementation
New separate placement_session.py, placement_hook.lua, placement_policy.py and verifier; accepted PT2C.4 files unchanged. One fresh disposable native session, exact accepted 816-frame scripted seed, then bounded visual policy. Lua permits fixed order RIGHT/SELECT/LEFT/LEFT/PLACE/STOP (or ABORT); SELECT and PLACE both use physical A, but are distinct logical commands. Policy may issue a step only when its current screen conditions and prior history permit; otherwise ABORT, no retries or alternate route planning. At each decision, the same accepted private FIFO rendezvous holds the emulator at the fresh screenshot boundary with neutral keys. New perception uses visible Storage tool and prompt, a unique fully outlined 32x32 screen-space cursor rectangle, inventory HUD crops for exactly 3/3 or 0/1, and the visible Outpost online notice. No diagnostic inputs in policy, no arbitrary memory access. Require leftward cursor movement between successive captures (same y, positive movement up to 16 screen pixels), correct material signature, visible valid placement prompt before PLACE. Confirm only when the new post-place observation combines changed visible inventory, Outpost online, unchanged cursor and invalid site. No generic OCR or world-coordinate inference. The known two-left route and command order are deliberate constraints, not autonomous site search.

Separate retrospective scalar evaluator checks no pre-placement changes during frames 816–960, exactly one material debit during the 18-frame press, 0 scrap/1 stone thereafter, and correct rebuilt cache at the first greater simulation tick after debit. Expected mode 2, active_count 3, store 1, power 4/2/2; no further placement. Existing raw intermediate cache values retained. No per-cell telemetry newly introduced; exact reference parity verifies the same route as accepted PT2A.2, not general topology. This is not an OS policy sandbox. The scripted seed remains unchanged. No native adapter, gameplay or main changes.

Bounds: one supervised child, 660 boot frames, maximum 1068 replay frames, six decisions, 30s wall/10s stall, command-send deadline 5s. The opt-in --withhold-first diagnostic deliberately sends no first command after recognizing the initial Factory/Extractor observation; independent existing supervisor must terminate/reap the stalled child, leave exact prefix evidence, and remove the private FIFO. This intentionally incomplete test is not gameplay success. A forced termination may lack a native cleanup marker; record actual signals and exit code, do not require graceful exit. No other process is targeted.

## Preflight
[PT2C5_PREFLIGHT.json](evidence/PT2C5_PREFLIGHT.json) records five exact locally tested Git blobs. Ten isolated new unit tests passed (0.047s), with existing pt1 HERE/sha shim; full suite not run. Actual Lua 5.4 mock and real local FIFO/controller passed 1068 frames, 1069 aligned scalar labels, 49 archived captures, exact input trace (renamed labels), decision log, neutral STOP and callback removal; mock scalar values zero, not native evidence. Offline fixture used exact accepted parent archive, repeated byte-identical stdout, and its first 912 inputs/913 scalar samples/43 screenshots match accepted continuous selection. Production native launcher and intentional native fault test remain pending.

## Local gates
Use isolated playtesting checkout, existing Python/Pillow and accepted runtime.
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 135/135 tests (125+10); stop on failure.

```sh
PARENT="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_placement.py "$PARENT" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
cat "$OUT/fixture.json"
```
Expected PLACEMENT_FIXTURE_VALID, exit 0, native_executed=false, stdout SHA256 745c28b60a089ac3b5447f1a87cefa8d5a05ceaf9cc6dd1271dfe361a85f99b5.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT"
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Pinned runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0; PARENT 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971. Protocol 2 mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. Verify actual linked core; no rebuild or replacement. Stop on mismatch.

### Native success A
```sh
python3 tools/playtest/placement_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/A"
echo "placement A exit=$?"
python3 tools/playtest/verify_placement.py "$PARENT" --output-root "$OUT" --trial A
echo "reference gate exit=$?"
```
Expect CONTINUOUS_PLACEMENT_VALID and PLACEMENT_REFERENCE_MATCHED, both exit 0. One native session, 1068 replay frames (origin 660, final absolute 1727), 60 heartbeats, 49 PNGs, 1069 scalar rows, 48 action windows, six numbered requests. Expected decisions at frames:
- 816 RIGHT, Factory/Extractor
- 864 SELECT (A), Factory/Storage Ready
- 912 LEFT, Storage invalid, cursor [106,56], inventory 3/3
- 936 LEFT, Storage invalid, cursor [98,56], inventory 3/3
- 960 PLACE (A), Storage valid, cursor [90,56], inventory 3/3
- 1068 STOP, Storage tool invalid at same cursor, inventory 0/1, Outpost online.
Expected debit frame 964, first later tick 997; settled scalar mode 2, scrap 0, stone 1, active_count 3, store 1, power gen4/used2/demand2. Reference verifier compares all input and scalar samples and screenshot hashes against accepted parent with dynamic action/checkpoint labels mapped by ordinal. Visually inspect all six decision captures, especially green valid outline and final depot. Stop if any gate fails; preserve evidence without local modifications.

### Native success B and pair
Only after A passes:
```sh
python3 tools/playtest/placement_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/B"
echo "placement B exit=$?"
python3 tools/playtest/verify_placement.py "$PARENT" --output-root "$OUT"
echo "pair gate exit=$?"
```
Expected CONTINUOUS_PLACEMENT_VALID, PLACEMENT_PAIR_MATCHED, exit 0. Both complete native child processes with cleanup markers/reaping, no signals, identical decisions, reports, inputs, telemetry, events and scenario bytes; screenshot hashes match accepted reference. No all-state or performance claim.

### Native fault F (intentional withheld decision)
Only after success pair passes:
```sh
python3 tools/playtest/placement_session.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/F" --withhold-first
echo "withheld watchdog gate exit=$?"
sha256sum "$ROM"
git status --short
```
Expected WITHHELD_COMMAND_WATCHDOG_VALID, exit 0 (diagnostic pass only); first ready marker at 816 and exactly 816 inputs/817 scalar samples/39 PNGs matching parent, no additional request or action. Process STALL_TIMEOUT, SIGTERM recorded, nonzero native exit, reaped, private FIFO absent, last heartbeat replay 810 or 816 depending on interrupted callback behavior; report actual cleanup marker/signals. Do not expect complete replay report/events/result if child killed. The fault gate reads and checks raw prefix; it intentionally does not mark complete gameplay evidence. If timeout fails or different progress occurs, preserve first failure and stop.

## Return packet
HEAD, 135-test transcript, fingerprints, fixture JSON/hash and exit, A/B/F stdout and exits, reference and pair JSON and exits, successful A/B allowlisted seed/final-scenario, manifest/environment, inputs/result/report/process/telemetry CSV+report/events, decisions/selection-report and all PNGs/ready markers. F include seed, manifest/environment, withheld.json, selection-report.json, process.json, raw inputs/telemetry, first ready marker and 39 PNGs, optional partial result if present. Exclude FIFO, generated Lua, ROM/save/native binaries, runtime directories and personal paths in logs. Expected three sessions total (two successful and one intentional incomplete), 2952 input records, 2955 scalar samples, 137 PNGs, 13 ready markers. ZIP hash; no binaries. Return first partial evidence instead of retrying. After acceptance: PT3 objective-driven industrial gameplay using broader observation-driven navigation and construction; scripted seed and bounded route limitations remain. No general autonomy, held-out visual robustness, OS policy isolation, raids, research/batteries, persistence, balance, audio/FPS acceptance or gameplay/main edits.
