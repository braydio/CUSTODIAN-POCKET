# PT2A.3 — First conveyor transfer and fixed-cell observations

## Parent and scope
PT2A.2 is closed: owner-confirmed 65/65 offline tests and PACED_ECONOMY_VALID at fa3b291, no repeated native runs. See evidence/PT2A2_ACCEPTANCE.json. The previous synchronous-cache timing correction remains intact. We now test actual extractor-to-storage transport and read-only local machine/belt buffers, not a general world map or coherent snapshot.

Exact pinned RC35E source archive, ROM and previously rebuilt ELF rehashed; all six array symbol bases/sizes checked against nm and source. See evidence/PT2A3_SOURCE_CHECK.json. Schema telemetry/rc35e.transfer.schema.json is separately fingerprinted. Five fixed cells, six fields each: building kind, raw input, output, machine progress, raw belt payload byte, two-bit power. Read only these 30 values via emu:read8; no arbitrary address or coordinates, no memory writes. The raw belt byte may include reservation flags (4/8) while transport executes, and power can be in flight during status(). Require actual unflagged RAW=1 samples on each route belt, correct retained anchor kinds at the first later tick after each construction debit, and positive storage accumulation during a neutral-input window. No claim of atomicity, exact conservation, individual-item tracking or universal logistics correctness. No fair policy access. Active hostile, battery/research, dynamic topology and general ports remain untested.

## Route
Use rc35e-first-transfer.json, SHA256 c2fe630b33ee90b3e231d9ed230c05e359390f0250c341ee36b25f9a2e774a0b. Entire accepted 1740-frame paced economy prefix unchanged. Append legal controller actions: after collecting 4 scrap, reopen build catalogue, L to belts, Left wraps to west, select, move cursor from (33,95) up twice and left once, place west belt (32,93), settle, reopen and select south, move left, place south belt (31,93), settle, exit, wait 900 neutral frames. Extractor anchor (32,94), solar (34,94), storage (30,94), storage receives at footprint (31,94). Costs 1 scrap per belt, final carry 2 scrap / 1 stone. Host wrapper using unchanged exact game source and update(mask) once per two planned frames initially exposed one-tile cursor offset; corrected route passed and stored 2 -> 7 raw units during wait. No native production quantity or timing inferred from host. Preserve first native failure if any. Six new tile tests passed in blob-verified isolated harness; generated combined Lua passed a 4-frame mock run with correct packed power decoding. Full suite and real native integration pending. No native adapter or gameplay changes.

## Gates
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 72 tests (65 prior + six tile + one CLI case). Stop on failure. Use existing pinned native runner/core/ROM; no rebuild:
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
SCEN=tools/playtest/scenarios/rc35e-first-transfer.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$SCEN"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Expected runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1. Protocol 2, upstream 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. New scenario hash above. Stop on mismatch.

### 1. Expanded scalar-only control C
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SCEN" --boot-frames 660 --telemetry --frame-telemetry --infrastructure-telemetry
echo "control exit=$?"
```
Expected COMPLETED, TELEMETRY_VALID, DIAGNOSTIC_EVENTS_DERIVED; 3426 replay frames, 139 heartbeats, 86 PNGs, 3427 scalar samples, 85 action windows. Initial and first 55 action boundary screenshots must match accepted parent exactly; all first 1741 scalar rows and first 1740 inputs match parent. Set C to printed run directory and PARENT to actual saved prior packet:
```sh
C="/actual/control"
PARENT="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
python3 - "$C" "$PARENT" <<'PY'
import csv,hashlib,io,json,sys,zipfile
from pathlib import Path
c=Path(sys.argv[1]); p=Path(sys.argv[2])
assert hashlib.sha256(p.read_bytes()).hexdigest()=="0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971"
with zipfile.ZipFile(p) as z:
    prefix="expanded-A/"
    old=z.read(prefix+"telemetry.csv").decode().splitlines()
    new=(c/"telemetry.csv").read_text().splitlines()
    assert len(old)==1742 and new[:len(old)]==old
    old=z.read(prefix+"inputs.csv").decode().splitlines()
    assert len(old)==1741 and (c/"inputs.csv").read_text().splitlines()[:len(old)]==old
    old=json.loads(z.read(prefix+"report.json"))["screenshots"]
    new=json.loads((c/"report.json").read_text())["screenshots"]
    assert len(old)==56 and all(new.get(k)==v for k,v in old.items())
    print("accepted parent prefix matches")
with (c/"telemetry.csv").open(newline="") as f:
    rows=list(csv.DictReader(f))
assert len(rows)==3427
checkpoints={r["checkpoint"].split("_",1)[1]:r for r in rows if not r["checkpoint"].startswith("frame_")}
for label,scrap in (("collect_output_release",4),("place_west_release",3),("place_south_release",2)):
    r=checkpoints[label]
    assert (int(r["scrap"]),int(r["stone"]))==(scrap,1),(label,r)
r=rows[-1]
assert tuple(int(r[k]) for k in ("mode","scrap","stone","active_count","power_gen","power_used","power_demand","store"))==(1,2,1,5,4,2,2,1),r
print("scalar control gates pass")
PY
echo "parent/control gate exit=$?"
```
Visually verify correct belt catalogue/selection, two actual belt placements at intended positions/directions and visible cargo if captured. The control's scalar observations alone cannot establish storage inventory; that is the tile gate. If first semantic gate fails, stop, retain all raw evidence, do not adjust schedule or rerun until new handoff.

### 2. Tile-enabled A and B
After control passes, run two independent copies:
```sh
for trial in A B; do
  python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SCEN" --boot-frames 660 --telemetry --frame-telemetry --infrastructure-telemetry --tile-telemetry
  rc=$?
  echo "tile $trial exit=$rc"
  [ "$rc" -eq 0 ] || break
done
```
Expected same counts as C, 3427 rows in tiles.csv (33 columns including three alignment columns), tile-report.json status TRANSFER_SEMANTICS_VALID, wrapper exit 0. Tile schema SHA256 c4205573563d801ca7a3f3bc8398b3208f7c0668f91d2335d348c6ab565d3de6. Scenario-specific verifier rejects missing/misaligned/out-of-range tile rows, missing construction debit/anchor, absent subsequent tick within 120 frames, missing unflagged cargo on either belt, storage nonzero before south placement, failure to increase stored raw during final 900-frame idle, inventory/mode changes during idle, decreases/excess capacity (20), or wrong final power/active count. Original raw telemetry and transitions remain unmodified. No specific required delivered quantity beyond positive stock and actual increase over wait. If first trial fails, stop; no B retry.

### 3. Compare all three
Set A/B to actual paths and run:
```sh
A="/actual/tile-A"
B="/actual/tile-B"
python3 tools/playtest/compare_runs.py "$A" "$B" --strict-frame-origin
echo "strict exit=$?"
cmp "$A/tiles.csv" "$B/tiles.csv"
echo "tile CSV exit=$?"
cmp "$A/tile-report.json" "$B/tile-report.json"
echo "tile verdict exit=$?"
python3 - "$C" "$A" "$B" <<'PY'
import json,sys
from pathlib import Path
c,a,b=map(Path,sys.argv[1:])
for p in (a,b):
    for n in ("inputs.csv","telemetry.csv","events.json"):
        assert (p/n).read_bytes()==(c/n).read_bytes(),n
    assert json.loads((p/"report.json").read_text())["screenshots"]==json.loads((c/"report.json").read_text())["screenshots"]
    m=json.loads((p/"manifest.json").read_text())
    assert m["tile_schema_sha256"]=="c4205573563d801ca7a3f3bc8398b3208f7c0668f91d2335d348c6ab565d3de6"
    t=json.loads((p/"tile-report.json").read_text())
    assert t["status"]=="TRANSFER_SEMANTICS_VALID",t
    print(p.name,t)
print("scalar, events, inputs and screenshot noninterference pass")
PY
echo "noninterference exit=$?"
sha256sum "$ROM"
```
All comparisons must pass. Preserve original parent and failing evidence. No all-state equality, performance/FPS or causality claim. Native transfer acceptance requires actual route visuals, correct anchor kinds and observed cargo, and storage accumulation with no manual interaction.

## Return packet
HEAD, clean status, full 72-test transcript, runner/core/ROM/scenario fingerprints, C/A/B allowlisted manifests/environment/input/result/reports/runner-report/raw PNGs/telemetry CSV and report/events; tiles.csv and tile-report.json for A/B; parent/control/strict/cmp/noninterference output and exit statuses, observed start/end storage amounts and belt payload observations. ZIP checksum, no ROM/save/ELF/source archives/native binaries/generated Lua/runtime or local paths in log copies. Stop at first failing gate. Following acceptance, consolidate tile observations into a versioned per-structure/port contract and add a bounded active hostile observation scenario as PT2A.4 or PT2B depending on remaining coverage; preserve separate privileged oracle and fair perception requirements. No gameplay/main changes or mandatory CI.
