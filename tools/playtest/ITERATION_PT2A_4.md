# PT2A.4 — Active patrol contact and fixed-slot hostile observation

## Parent disposition and boundary
PT2A.3 accepted: [canonical record](evidence/PT2A3_ACCEPTANCE.json). 291-entry packet SHA256 034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280, all 258 PNGs, 10,278 controller records, 10,281 scalar observations, 6,854 aligned tile observations independently verified, original PT2A.2 parent prefix matched and both tile verdicts recomputed. Storage 2 -> 6 during 900 neutral frames. No exact conservation or whole-state claim. Preserve that independent economy lane unchanged.

This iteration deliberately validates an existing nearby sentinel patrol before raid behavior. It adds nine read-only fields for fixed enemy pool slot 0, with exact ELF and source layout (11 entries x 26 bytes; enemies at 0x0203b108). Fields x,y (signed little-endian 16-bit), hp,state,alert,wind,cool,raid,kind (u8); 11 byte reads per sample. No scanning, injection, arbitrary addresses, persistent IDs or fair visibility claim. The existing 32-field dense profile remains unchanged. Fixed slot identity valid only in this fresh scripted scenario. Native frame samples can interrupt simulation work; report sampled alert, windup and HP loss, not an atomic snapshot or uniquely attributable hit. No active raid, battery, research, general actors, balance, FPS/audio or persistence verdict.

See [source check](evidence/PT2A4_SOURCE_CHECK.json): exact prior ROM/ELF rehashed and source inspection, host sizeof/offsetof, separate HOST legal-input route. Host moved east, north, east to a sentinel; passive wait observed HP 100 -> 90 -> 80 -> 70. No state writes, no enemy injection. Native timing and exact HP quantity not assumed. Seven isolated Git-blob-matched patrol tests pass; generated combined Lua in Lua 5.4 mock completed all 910 frames with 911 aligned rows, 10021 byte reads, 29152 scalar reads and 12 screenshots. Initial mock detected copied ROM identity omission; corrected using accepted infrastructure schema and independent cross-schema test. Full local suite and real native execution pending.

## Local execution
Fresh no-save runs in isolated playtesting checkout, same protocol 2 runner and exact RC35E; no native rebuild.
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 80 tests (72 prior + seven patrol tests + one CLI case). Stop at failure.
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
SCEN=tools/playtest/scenarios/rc35e-patrol-contact.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$SCEN" tools/playtest/telemetry/rc35e.patrol.schema.json
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Expected runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; scenario 88911a8ac34482cc4f68f4c3fcd11b85da3b8ecac746b2df1fad4019c4269199; patrol schema c56f222b20359fe0a7ba9b3231773cebf0584a008c157b6da87c6cc745b4fdf5. Upstream 26b7884bc25a5933960f3cdcd98bac1ae14d42e2 protocol 2. Stop on mismatch.

### Gate C — Scalar control, independent fresh patrol lane
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SCEN" --boot-frames 660 --telemetry --frame-telemetry --infrastructure-telemetry
echo "control exit=$?"
```
Expected COMPLETED, TELEMETRY_VALID, DIAGNOSTIC_EVENTS_DERIVED; 910 replay frames (absolute 660..1569), 55 heartbeats, 12 PNGs, 911 scalar samples, 11 action windows. First five steps (490 frames) equal accepted PT1.3 world entry; no replay of economy required. Visually verify world, legal east/north/east approach, enemy contact and passive wait screenshots. Set C to actual printed dir; check scalar gate:
```sh
C="/actual/control"
python3 - "$C" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]); t=json.loads((p/"telemetry-report.json").read_text())
r=t["observations"]; assert len(r)==911 and t["status"]=="TELEMETRY_VALID"
assert r[0]["hp"]==100 and r[730]["hp"]==100
assert 0<r[-1]["hp"]<100
assert all((x["px"],x["py"],x["mode"])==(r[730]["px"],r[730]["py"],1) for x in r[730:])
assert all(x["raid_active"]==0 and x["raid_number"]==0 for x in r)
print("passive contact scalar gate",r[730]["hp"],r[-1]["hp"],r[730]["px"],r[730]["py"])
PY
echo "scalar contact gate exit=$?"
```
HP at start of neutral wait must be 100; some loss during wait but survive; no required exact final HP or specific movement displacement. If native route fails or damage begins early, stop and preserve first failure (do not reinterpret host result or rerun for a pass).

### Gate A/B — Fixed-slot observation
Only after C passes:
```sh
for trial in A B; do
  python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SCEN" --boot-frames 660 --telemetry --frame-telemetry --infrastructure-telemetry --patrol-telemetry
  rc=$?
  echo "patrol $trial exit=$rc"
  [ "$rc" -eq 0 ] || break
done
```
Expect same execution counts, 911 aligned rows in patrol.csv (12 columns: three metadata + nine fields), patrol-report.json PATROL_CONTACT_VALID. Slot 0 initial (712,1448), hp4, sentinel kind0, not raid, alert0; fixed identity/HP retained. An active alert/state1 sample, at least one windup entry during passive wait, preceding sampled windup before first HP decrease (or wind already active at wait start), no healing/movement during wait and surviving player HP decrease. No unique attribution of damage to slot0 solely from coincident state. Stop on first failure.

### Compare all three
```sh
A="/actual/patrol-A"
B="/actual/patrol-B"
python3 tools/playtest/compare_runs.py "$A" "$B" --strict-frame-origin
echo "strict exit=$?"
cmp "$A/patrol.csv" "$B/patrol.csv"
echo "patrol CSV exit=$?"
cmp "$A/patrol-report.json" "$B/patrol-report.json"
echo "patrol verdict exit=$?"
python3 - "$C" "$A" "$B" <<'PY'
import json,sys
from pathlib import Path
c,a,b=map(Path,sys.argv[1:])
for p in (a,b):
    for n in ("inputs.csv","telemetry.csv","events.json"):
        assert (p/n).read_bytes()==(c/n).read_bytes(),n
    assert json.loads((p/"report.json").read_text())["screenshots"]==json.loads((c/"report.json").read_text())["screenshots"]
    m=json.loads((p/"manifest.json").read_text())
    assert m["patrol_schema_sha256"]=="c56f222b20359fe0a7ba9b3231773cebf0584a008c157b6da87c6cc745b4fdf5"
    report=json.loads((p/"patrol-report.json").read_text())
    assert report["status"]=="PATROL_CONTACT_VALID",report
    print(p.name,report)
print("scalar, input, event and visual noninterference pass")
PY
echo "noninterference exit=$?"
sha256sum "$ROM"
```
All comparisons must pass; record actual alert frame, windup frames, sampled damage frames/HP and visual review. No live policy or simulation time inferred from emulator-frame timing.

## Return packet
HEAD, 80-test transcript, fingerprints, C/A/B manifests/environment/input/result/reports/runner-report/12 PNGs each/telemetry CSV+report/events, A/B patrol CSV+report, scalar/strict/CSV/verdict/noninterference outputs and exits, visual contact observations. Allowlist and hash ZIP; omit ROM, saves, source, ELF, native binaries, generated Lua and runtime directories; redact local paths. Return first failure instead of retrying. Following acceptance: PT2B versioned observation and event contracts with explicit unknown/in-flight semantics and general structure/actor capability boundaries; active raids are separate predeclared native objective, not inferred from passive patrol. PT2C fair perception prior to autonomous policy. No gameplay/main changes or mandatory CI.
