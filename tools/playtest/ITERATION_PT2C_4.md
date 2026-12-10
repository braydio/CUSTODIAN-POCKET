# PT2C.4 — Persistent native selection rendezvous

## Parent and scope
PT2C.3 accepted: [record](evidence/PT2C3_ACCEPTANCE.json). Exact 313-entry archive SHA256 53edcc379575b1104fe619d0a6b08c1805f8d3131d88f73d9d47376f9574314f. Independently verified 246 decoded/hash-matched PNGs, 5184 input records, 5190 scalar rows, original parent/each subsequent prefix, complete cleanup and pair/fixture parity. Transcript 118 tests in 7.291s (owner report 7.295s). Native runner/core fingerprints owner-recorded. Accepted actual conditional inputs through fresh replays, not continuous control.

PT2C.4 retains the accepted 38-step, 816-frame scripted seed but extends generated dense Lua with a bounded local rendezvous. At the end of the current schedule, screenshot and scalar sample are captured and inputs flushed; keys neutralized, numbered ready marker atomically published, then Lua blocks opening/reading a private FIFO. No emulator frames advance while blocked. The Python controller worker consumes only the current PNG and its own issued-command history for policy decisions, verifies frame/name sequence and allowed recommendation, and sends a numbered fixed command. Lua independently restricts order, duplicate commands, waits and decision count. Only RIGHT once, A once, neutral WAIT or STOP after both commands; no placement, general input channel, memory writes, external network or save backing. One continuous native child is monitored by existing Protocol 2 supervisor on main thread; per-session wall 30s, stall 10s, command-send deadline up to 5s, maximum five decision captures, two 30-frame waits and 972 replay frames. Watchdog kills/reaps blocked owned child if command never arrives; successful clean exit required. POSIX FIFO and native embedded Lua io/os support are prerequisites. No C adapter, gameplay or accepted replay changes. Trusted same-process policy is not OS isolation.

Parent-prefix and no-placement checks are performed retrospectively after the native child exits; they do not inform the policy. The final dynamically extended manifest has its own engine identity and is intentionally not ingested by the current general batch engine allowlist. Uses existing protocol validator, pt1.report, telemetry.inspect, event derivation and selection snapshot/prefix/outcome checks directly.

## Preflight
[record](evidence/PT2C4_PREFLIGHT.json) pins exact three new Git blobs. Seven actual isolated tests passed (0.104s), including real FIFO delivery, no-reader/no-request deadlines and invalid sequence/budget choices. Actual Lua 5.4 shared-library execution of generated replay + real FIFO/controller with accepted stage-03 archived screenshot fixtures: 912 mock frames, 913 aligned scalar labels, 43 captures, exact native input CSV and decision log, neutral keys and normal callback removal. Mock scalar reads were zero, not native measurements. Separate actual supervisor check on synthetic child blocked at FIFO: after two startup heartbeats, STALL_TIMEOUT, SIGTERM, rc -15, reaped. Initial shorter timeout expired before heartbeat; repeated with 1.5s stall to verify the actual blocked-child condition. Native embedded Lua and production launch path not tested. Full suite pending.

## Local execution
In isolated playtesting clone:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 125 tests (118+7). Stop at first failure. Keep Pillow environment unchanged.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
PARENT="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
PRIOR="$HOME/Downloads/PT2C3-native-selection-evidence.zip"
OUT="$(mktemp -d)"
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" "$PRIOR"
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Exact pinned runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0; PARENT 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971; PRIOR 53edcc379575b1104fe619d0a6b08c1805f8d3131d88f73d9d47376f9574314f. Same upstream mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2 protocol 2. No rebuild. Stop if missing/mismatch.

### Trial A
```sh
python3 tools/playtest/continuous_selection.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/A"
echo "continuous A exit=$?"
```
Expected CONTINUOUS_SELECTION_VALID, exit 0; one printed run directory, 912 frames (origin 660, final absolute 1571), 55 heartbeats, 43 PNGs, 913 scalar rows, 42 action windows; decision requests at relative 816/864/912, RIGHT/A/STOP, zero neutral waits. STOP releases keys and completes normally. Final sampled mode 2, 3 scrap/3 stone, active_count 2, store 0, generation 4, used/demand 2. No placement. If transport fails, preserve process.json, generated evidence, controller error and first failure; no second trial or retry. Do not modify runner/Lua or change deadlines. Native Lua standard-library compatibility is explicitly pending.

### Compare A with accepted fresh-replay final stage
```sh
python3 - "$OUT/A" "$PRIOR" <<'PY'
import hashlib,json,sys,zipfile
from pathlib import Path
base=Path(sys.argv[1]); prior=Path(sys.argv[2])
assert hashlib.sha256(prior.read_bytes()).hexdigest()=="53edcc379575b1104fe619d0a6b08c1805f8d3131d88f73d9d47376f9574314f"
runs=list(base.glob("pt2c4-*/pt1-*")); assert len(runs)==1
r=runs[0]; verdict=json.loads((r/"selection-report.json").read_text())
assert verdict["status"]=="CONTINUOUS_SELECTION_VALID" and verdict["native_session_continuous"] is True
assert verdict["final_frame"]==912 and verdict["issued"]==["RIGHT","A"] and verdict["neutral_waits"]==0
with zipfile.ZipFile(prior) as z:
    old=json.loads(z.read("A/selection-report.json"))
    assert verdict["decisions"]==old["decisions"] and verdict["retrospective_outcome"]==old["retrospective_outcome"]
    p="A/stage-03/"
    for n in ("inputs.csv","telemetry.csv","telemetry-report.json","events.json"):
        # Compare JSON structurally; CSV exactly.
        new=(r/n).read_bytes(); ref=z.read(p+n)
        assert (json.loads(new)==json.loads(ref) if n.endswith(".json") else new==ref),n
    images=json.loads((r/"report.json").read_text())["screenshots"]
    assert images==json.loads(z.read(p+"report.json"))["screenshots"] and len(images)==43
    for n,h in images.items(): assert hashlib.sha256((r/n).read_bytes()).hexdigest()==h
proc=json.loads((r/"process.json").read_text())
assert proc["heartbeat_count"]==55 and proc["returncode"]==0 and proc["reaped"] and proc["cleanup_marker"]
assert not list(r.glob("*.fifo"))
print("CONTINUOUS_REFERENCE_MATCHED")
PY
echo "reference comparison exit=$?"
```
Visually inspect three decision screenshots (038_reopen_for_storage_release.png, 040_policy_01_release.png, 042_policy_02_release.png). All expected matches required; even a valid selection with waits is not the predeclared deterministic gate. If mismatch, stop and return evidence.

### Trial B and pair
Only after A passes:
```sh
python3 tools/playtest/continuous_selection.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/B"
echo "continuous B exit=$?"
python3 - "$OUT" <<'PY'
import json,sys
from pathlib import Path
root=Path(sys.argv[1]); runs=[]
for name in ("A","B"):
    p=list((root/name).glob("pt2c4-*/pt1-*"));assert len(p)==1;runs.append(p[0])
a,b=runs
for n in ("decisions.json","selection-report.json","inputs.csv","telemetry.csv","telemetry-report.json","events.json","final-scenario.json"):
    assert (a/n).read_bytes()==(b/n).read_bytes(),n
assert json.loads((a/"report.json").read_text())["screenshots"]==json.loads((b/"report.json").read_text())["screenshots"]
for r in runs:
    p=json.loads((r/"process.json").read_text())
    assert p["status"]=="EXITED" and p["returncode"]==0 and p["heartbeat_count"]==55 and p["cleanup_marker"] and p["reaped"] and p["signals"]==[]
    assert p["last_progress"]=={"phase":"replay","frames":912}
    assert len(list(r.glob("decision-*.ready")))==3
print("CONTINUOUS_SELECTION_PAIR_MATCHED")
PY
echo "pair gate exit=$?"
sha256sum "$ROM"
git status --short
```
Expected CONTINUOUS_SELECTION_PAIR_MATCHED, exit 0.

## Return packet
HEAD, 125-test transcript, runtime/parent/prior fingerprints, A/B stdout/exits and reference/pair comparison outputs, both allowlisted run packets: seed.json, final-scenario.json, manifest/environment, process.json, inputs/result/report/telemetry CSV+report/events, decisions and selection-report JSON, three numbered ready marker text files and all PNGs. Include visual notes, ZIP SHA256. Omit ROM/save/binaries/ELF/generated Lua/runtime/FIFO; no personal paths in log copies. Successful pair: two native replay sessions, 1824 input frames, 1826 scalar rows, 86 PNGs. No claim of general live policy isolation, full gameplay autonomy, balance, audio/FPS or persistence. Next after acceptance: continuous-session fault handling and visible cursor/placement objective, then PT3 natural industrial objective. No gameplay/main edits or mandatory CI.
