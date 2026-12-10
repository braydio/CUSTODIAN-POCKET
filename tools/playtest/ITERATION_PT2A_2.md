# PT2A.2 — First powered economy and infrastructure observations

## Final native disposition — semantic gate correction (2026-12-10)

PT2A.2 native evidence ACCEPTED at the documented scope: [acceptance record](evidence/PT2A2_ACCEPTANCE.json). At d6dc45d, the 60-test suite passed; C/A/B completed 1740 frames, 1741 observations, 56 checkpoints and 55 actions each. Original expanded assertion failed at solar release (0 active, 0 generation), and the preserved report correctly stops there. Source and native evidence show that status() synchronously resets and rebuilds aggregates; emulator-frame sampling can observe partially executed status()/allocate_power(). Solar debit at 585, first later tick 617 (active 1/gen 4); extractor debit 669, first later tick 701 (active 2/gen 4/demand 2/used 2); storage debit 964, first later tick 997 (active 3/store 1/gen 4/demand 2/used 2). Values remain correct until next placement and through final collection. All original inventory/visual gates and inactive sentinels independently verified. No schema or gameplay edits; no general atomicity claim.

**Supersedes the historical fixed-release cache assertions below.** The corrected gate is a specific, source-based first subsequent tick rule, not an arbitrary later sample search. Economic targets unchanged; record retains original failure. No new native run is required. Do not change the raw CSV, JSON events or original scenario. Orchestrator ran five new semantic tests and the exact committed verifier on the original archived packet; both passed. Full local 65-test suite remains pending. Owner next:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
EVIDENCE="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
sha256sum "$EVIDENCE"
python3 tools/playtest/check_first_power.py "$EVIDENCE"
echo "offline semantic verifier exit=$?"
```
Set EVIDENCE to actual saved path if elsewhere. Expected 65 tests and PACED_ECONOMY_VALID, exit 0, archive SHA256 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971. Return HEAD, test count/exit and verifier JSON; no new ZIP or native runs needed. PT2A.3 is next: design per-structure/port/buffer observations and a real extractor-conveyor-storage transfer test, preserving asynchronous raw fields and distinguishing verified stable observations from in-flight cache samples. Historical instructions below are retained as prior handoff evidence, not current execution requirements.


## Native timing correction — 2026-12-10
Original handoff 9c1688e passed all 60 offline tests and mechanical native replay but failed storage selection. See [independently verified failure record](evidence/PT2A2_FIRST_NATIVE_FAILURE.json). Original scenario preserved unchanged as negative evidence. The actual tool remained Extractor; prior construction notice was stale. Inventory debit at replay frame 669, next tick change 701; both six-frame catalogue inputs occurred in that plateau. Native sampling latency is strongly supported, but exact button polling is not directly traced. Corrected rc35e-first-power-paced.json preserves every step through place_extractor_release (678 frames), adds 90 neutral frames after extractor, increases edge-triggered catalogue presses to 18 and releases to 30, retains six-frame directional cursor taps with 18-frame releases, uses 18-frame placement press and 90-frame release to settle before exiting, and spaces exit. Host preflight using the exact source at nominal half-rate updates passed selection, placement and collection; native timing still pending. No emulator or game changes and no relaxation of economic gates. Reuse existing runner, core and ROM. Rerun 60 tests, then run corrected scenario below. At reopen_for_storage_release verify Factory catalogue visible; at storage_item_release verify Storage highlighted; at select_storage_release verify placement tool says Storage, not Extractor; at place_storage_release verify structure and debit. If any fail, preserve first failing gate; do not run expanded trials. All comparisons must use corrected scenario C/A/B only; old failed run is not comparable. New counts 1740 frames, 82 heartbeats, 56 PNGs, 1741 dense rows, 55 action windows. No fixed expected collection quantity beyond positive scrap. Original failure ZIP need not be reattached since independently verified.

## Parent and scope
PT2A.1 accepted: [independent acceptance](evidence/PT2A1_ACCEPTANCE.json), archive SHA-256 014f2764debee19cfa1e34d3d1be0438e54282945b1383b4dd1bb6dbdd4ee4f7. 54 offline tests, 39 PNGs, all 1,833 input rows; both 612-row traces and all 24 action summaries/32 sampled transitions independently reconstructed; parent archive independently hashed and compared. No game-state determinism or causality claim.

PT2A.2 adds a separately fingerprinted infrastructure profile of 32 read-only aligned IWRAM scalars (original 16 plus 16), using the exact RC35E source and rebuilt ROM/ELF. See [source check](evidence/PT2A2_SOURCE_CHECK.json) and [schema](telemetry/rc35e.infrastructure.schema.json). All added symbol addresses and widths verified by nm against byte-identical packed rebuild. No gameplay or native runner changes. The old core schema, original generation and events remain compatible. Use --telemetry --frame-telemetry --infrastructure-telemetry; 4096-frame cap. New discrete field events and per-action start/end/min/max for all 16 added fields. Active count is the grid active-list length, not a total count of all structures. Power fields are cached global allocation summaries, not per-network telemetry. Energy/capacity are raw watt-ticks (30 sim ticks/s), not watt-seconds; charge/draw are latest allocation rates. Research and raid target are signed cell indices (-1 = none). No hidden diagnostic fields are fair-policy inputs. Battery fields and raid/research sentinels are included; this early economy does not exercise active raids, battery charge/discharge or research. Individual structure slots, buffers, network topology and enemy actors remain next work.

Original legal-input scenario rc35e-first-power.json (retained as failed historical schedule) enters world, walks to scrap, harvests, uses construction catalogue to place solar at (34,94), extractor at (32,94), storage at (30,94), exits build, waits 600 emulator frames and collects extractor output. 1386 replay frames, 54 action windows, 55 PNGs, 1387 observations. Host check used exact source, temporary separate host test entrypoint with normal reset and title confirmation, legal update() calls only; no state writes. At nominal control cadence the host built all three and collected three scrap after waiting (native amount not assumed). Initial battery/lamp design was discarded because recipes need manufactured materials. 18 affected telemetry tests passed in isolated Git-blob-matched harness with pt1 HERE/sha shim; the 60-test suite passed locally on the original handoff; native storage selection failed and the corrected pacing gate is pending.

## Local gates
Use isolated playtesting checkout; keep originals:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 60 tests (54 prior + five infrastructure tests + one CLI case). Stop on error. Reuse existing exact Protocol 2 runner and RC35E ROM; no rebuild or download:
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
SCEN=tools/playtest/scenarios/rc35e-first-power-paced.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Expected runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1. Stop on mismatch. First run dense core control C, inspect screenshots (including harvest, all three structures, output collection) and telemetry. No repeated retries or in-run intervention.
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SCEN" --boot-frames 660 --telemetry --frame-telemetry
echo "core control exit=$?"
```
Expected 1740 frames, 82 heartbeats, 56 PNGs, 1741 valid observations, 55 action summaries and normal completion. Core acceptance is not just replay completion: after harvest release scrap=12; after solar release scrap=8/stone=6; after extractor release scrap=3/stone=3; after storage release scrap=0/stone=1; after collect release scrap>0. Check visuals; if actual native timing differs, stop and report first failed action and raw evidence, do not claim construction success. Storage is built but not connected by belt; collection directly from extractor is intentional. No material injection.

Run two expanded trials only after the control gates pass:
```sh
for trial in A B; do
  python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SCEN" --boot-frames 660 --telemetry --frame-telemetry --infrastructure-telemetry
  rc=$?
  echo "infrastructure $trial exit=$rc"
  [ "$rc" -eq 0 ] || break
done
```
Expected same execution counts, profile infrastructure, TELEMETRY_VALID, DIAGNOSTIC_EVENTS_DERIVED, COMPLETED; expanded schema SHA256 e1d32f1a65cc5841232434ca0c9608e084a731ece3dbc84483fcc29019f88ec4. Set C/A/B to actual printed run dirs:
```sh
C="/actual/core-control"
A="/actual/expanded-A"
B="/actual/expanded-B"
python3 tools/playtest/compare_runs.py "$A" "$B" --strict-frame-origin
echo "strict exit=$?"
cmp "$A/telemetry.csv" "$B/telemetry.csv"
echo "CSV exit=$?"
cmp "$A/events.json" "$B/events.json"
echo "events exit=$?"
python3 - "$C" "$A" "$B" <<'PY'
import csv,json,sys
from pathlib import Path
C,A,B=map(Path,sys.argv[1:])
def rows(p):
    with (p/"telemetry.csv").open(newline="") as f:
        return list(csv.DictReader(f))
c=rows(C)
assert len(c)==1741
assert len(c[0])==19
core_png=json.loads((C/"report.json").read_text())["screenshots"]
assert len(core_png)==56
for p in (A,B):
    m=json.loads((p/"manifest.json").read_text())
    assert m["telemetry_profile"]=="infrastructure"
    assert m["telemetry_schema_sha256"]=="e1d32f1a65cc5841232434ca0c9608e084a731ece3dbc84483fcc29019f88ec4"
    data=rows(p)
    assert len(data)==1741 and len(data[0])==35
    assert [{k:r[k] for k in c[0]} for r in data]==c
    assert (p/"inputs.csv").read_bytes()==(C/"inputs.csv").read_bytes()
    assert json.loads((p/"report.json").read_text())["screenshots"]==core_png
    e=json.loads((p/"events.json").read_text())
    assert e["profile"]=="infrastructure" and len(e["actions"])==55
    samples={r["checkpoint"].split("_",1)[1]:r for r in data if not r["checkpoint"].startswith("frame_")}
    expected={
      "harvest_scrap_release":{"scrap":12,"stone":8,"active_count":0},
      "place_solar_release":{"scrap":8,"stone":6,"active_count":1,"power_gen":4,"power_demand":0,"power_used":0},
      "place_extractor_release":{"scrap":3,"stone":3,"active_count":2,"power_gen":4,"power_demand":2,"power_used":2},
      "place_storage_release":{"scrap":0,"stone":1,"active_count":3,"store":1,"power_gen":4,"power_used":2},
    }
    for label,want in expected.items():
        actual={k:int(samples[label][k]) for k in want}
        print(p.name,label,actual)
        assert actual==want,(label,actual,want)
    assert int(samples["collect_output_release"]["scrap"])>0
    assert int(samples["exit_build_release"]["mode"])==1
    assert all(int(r["battery_count"])==0 and int(r["research_at"])==-1 and int(r["raid_target"])==-1 for r in data)
    print(p.name,"core projection, PNGs, inputs, construction and collection matched; collected",samples["collect_output_release"]["scrap"])
PY
echo "semantic/noninterference exit=$?"
sha256sum "$ROM"
```
Expect all comparisons exit 0. Validate actual screenshot/telemetry semantics, not just count equality. Note raw generated power, demand, allocation and inventory transitions; no per-node power claim, no transfer into storage asserted. If any assertion fails, capture actual values and stop. This scenario is a focused host-checked candidate, not native validated beforehand.

## Return packet and follow-on
HEAD, 60-test transcript/exit, runner/core/ROM fingerprints, all three run manifests, env, raw inputs/result/reports/runner-report/PNGs, telemetry.csv, telemetry-report.json, events.json, comparison outputs/exits and visual harvest/build/collect evidence; allowlist and hash archive; omit ROM/save/ELF/binaries/generated Lua/runtime directories and redact paths. Stop at first failure. PT2A.2 accepts expansion only at tested native semantic/noninterference scope. Next PT2A.3: bounded per-structure and buffer observation, actual conveyor-to-storage transfer, powered/unpowered topology and active hostile fields with source/ELF layout verification; PT2B/C contracts and fair perception follow. No whole-state, gameplay-release, FPS/audio, full persistence or balance acceptance; no mandatory CI/main merge.
