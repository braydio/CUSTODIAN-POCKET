# PT2A.1 — Dense scalar observations and first diagnostic events

## Parent acceptance
PT1.3 ACCEPTED, see evidence/PT1_3_ACCEPTANCE.json. Independently verified archive db7b0bed4767ec1f2b3a1af3a2c420232a11674c944b1cebf3a191442fa2ec8e (121 entries, 59 PNGs, all recorded input prefixes, both telemetry traces and schema/ELF identity). 47 tests, historical control and budget case, complete RC35E Fracture/title, world entry, two identical 13-row observation traces, no visible/input interference versus uninstrumented run. Fingerprints.txt records 17f8e9b; owner reports fast-forward to f704220, an evidence-only revision. Original binaries omitted; recorded before/after hashes equal. Redact absolute paths in hash-log copies. Previous failures preserved. PT1.3 acceptance is limited to transport, native smoke and checkpoint observation. No full-state, balance, native audio/FPS, fair perception or RC35E persistence claim.

## Scope
PT2A.1 preserves exact RC35E ROM and existing 16 read-only IWRAM scalars. No native code, memory writes, gameplay or policy changes. --telemetry alone retains checkpoint capture. --telemetry --frame-telemetry adds one scalar sample at every replay frame and one initial sample. At step boundaries the existing screenshot observation is used (no duplicate row); labels frame_00001 etc identify intermediate samples. Limit 4096 replay frames for this dense pilot. Existing screenshot schedule, controller inputs, version identity checks and runtime limits unchanged. Output is privileged diagnostic information; no visibility filtering or autonomous decision-making. Valid telemetry required for completion; events.json produced only after complete validated replay. Event derivation records actual sampled transitions (mode, confirmation, direction, locomotion, attack kind, raid active, HP and inventory), with frame and action-window label. Action summaries include start/end coordinates, signed displacement, sampled Manhattan path length, frames with movement/tick changes, stamina start/end/min, HP, attack/locomotion state sets and inventory delta. Frame-window association is not causal attribution; events can reflect ongoing effects from earlier actions. Tick-change count is not a simulation-time measurement. No hit/kill or gathering-success claim from B/A input alone. No event emitted for unchanged fields, and no event verdict for incomplete data.

Evidence from parent: walk +27px, left -27px, sprint +36px; sprint endpoint locomotion=0; heavy kind 4 and stamina 70, recovery 84. Dense trace should clarify transient movement/attack states and actual duration without assuming speed or attack success. Mode transition and attack entry/exit must be observed. Do not force an assertion that a particular transient enum appears; inspect source and actual sampled result.

Orchestrator validation: 13/13 affected tests (7 previous telemetry + 6 dense) passed in 0.014s in isolated harness using Git-blob-matched telemetry.py, observe_events.py, test_dense_telemetry.py, test_telemetry.py, replay.lua and schema, with minimal pt1 HERE/sha shim. Lua 5.4 mock replay: 4 frames, 80 scalar reads, 5 valid aligned rows, 3 screenshots, complete and keys released. Not real mGBA or full local test suite. Added one CLI test; expected total 54. Full CLI/native gate pending.

## Owner execution
In isolated clean playtesting clone:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 54 tests (47 prior + 6 dense + 1 CLI). Stop and report errors. No native rebuild required; reuse accepted protocol 2 runner and core:
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
SMOKE=tools/playtest/scenarios/rc35e-gameplay-smoke.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Expected runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d, linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83, ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1. Same pinned mGBA 0.10.5 protocol 2. If mismatch report instead of substituting. Existing RC35E intake archive is the historical uninstrumented/checkpoint control; no additional cinematic or uninstrumented replay needed.

Run two independent dense traces using same accepted 660-frame boot and 611-frame scenario:
```sh
for trial in A B; do
  python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SMOKE" --boot-frames 660 --telemetry --frame-telemetry
  echo "dense $trial exit=$?"
done
```
Each expected COMPLETED, TELEMETRY_VALID, DIAGNOSTIC_EVENTS_DERIVED, 611 input frames at 660..1270, 45 heartbeats, 13 PNGs, 612 observation rows (initial + 611), 12 action summaries. No change to cartridge or schema/ELF identity; engine hash different by design. Check actual output before proceeding. Set A/B to printed original run paths. Use previous PT1_3-evidence.zip in Downloads as accepted control (if moved, set OLD to its actual path):
```sh
A="/actual/path/to/dense-a"
B="/actual/path/to/dense-b"
OLD="$HOME/Downloads/PT1_3-evidence.zip"
python3 tools/playtest/compare_runs.py "$A" "$B" --strict-frame-origin
echo "strict exit=$?"
cmp "$A/telemetry.csv" "$B/telemetry.csv"
echo "dense trace compare exit=$?"
cmp "$A/events.json" "$B/events.json"
echo "event compare exit=$?"
python3 - "$OLD" "$A" "$B" <<'PY'
import csv,hashlib,io,json,sys,zipfile
from pathlib import Path
old=Path(sys.argv[1])
assert hashlib.sha256(old.read_bytes()).hexdigest()=="db7b0bed4767ec1f2b3a1af3a2c420232a11674c944b1cebf3a191442fa2ec8e"
with zipfile.ZipFile(old) as z:
    refs=[n for n in z.namelist() if n.endswith("/telemetry.csv")]
    assert len(refs)==2 and z.read(refs[0])==z.read(refs[1])
    ref=refs[0].rsplit("/",1)[0]+"/"
    boundaries=list(csv.DictReader(io.StringIO(z.read(refs[0]).decode())))
    reference_report=json.loads(z.read(ref+"report.json"))
    for arg in sys.argv[2:]:
        p=Path(arg)
        with (p/"telemetry.csv").open(newline="") as f:
            dense=list(csv.DictReader(f))
        assert len(dense)==612
        assert [r for r in dense if not r["checkpoint"].startswith("frame_")]==boundaries
        assert (p/"inputs.csv").read_bytes()==z.read(ref+"inputs.csv")
        assert json.loads((p/"report.json").read_text())["screenshots"]==reference_report["screenshots"]
        e=json.loads((p/"events.json").read_text())
        assert e["status"]=="DIAGNOSTIC_EVENTS_DERIVED"
        assert len(e["actions"])==12
        print(p.name, "612 samples; 13 accepted boundary rows, input trace and PNG hashes match")
        for a in e["actions"]:
            if a["action"] in ("walk_right","walk_left","sprint_right","held_b_heavy","recovery"):
                print(a)
        for ev in e["events"]:
            if ev["field"] in ("mode","menu_confirm","attack_kind","locomotion"):
                print(ev)
PY
echo "parent noninterference exit=$?"
sha256sum "$ROM"
```
Expected strict, dense CSV, event JSON and parent noninterference comparisons exit 0. Parent hash and trace comparison reads only prior evidence (no mutation); if ZIP unavailable return blocker rather than substitute. Confirm visually same world and heavy/recovery. Quantify frames with movement, stamina minima, attack/locomotion transition timings; state exact measured values including absence of expected transient state. No FPS claim from elapsed wall time. If a new dense trace differs at the original 13 checkpoints, reject noninterference and retain evidence. Source hash must remain unchanged. Do not repeatedly rerun until passing.

## Return and next
HEAD, 54-test transcript/exit, runner/core/ROM fingerprints, both full run packets including manifests/env/input trace/result/reports/raw 13 PNGs each, telemetry.csv, telemetry-report.json, events.json, strict/CSV/event/parent comparison output and exits, visual/semantic observations and prior/new process durations (descriptive only). Allowlisted ZIP, SHA256; exclude ROMs, saves, ELF, source archive, binaries, generated Lua/runtime and redact personal paths. If blocked, first failing gate. Upon acceptance, PT2A.2 expands version-bound diagnostic map to local structure counts, power, production/inventory and threat/raid data with exact source/ELF layout evidence; PT2B defines event/observation contracts and PT2C separates fair perception from privileged oracle before state-driven policies. No main merge, gameplay edits, mandatory CI or release acceptance.
