# PT3A.8 — Adaptive solar + extractor to complete industry

## Accepted parents
PT3A.7 acceptance: [record](evidence/PT3A7_ACCEPTANCE.json), execution a473bf902b0f79d867fc72d53d1cb9d6468022bf, archive SHA256 176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2. Independent raw evidence audit: 329 indexed payloads, 3864 inputs, 3868 scalar and tile rows each, 170 PNGs, 90 markers; exact parent prefix, both timing pairs, combined verifier byte-identical. 180 archived tests passed. Short confirmations930/942, late978/990. Parent PT3A.6 integrated production archive SHA256 b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435, accepted complete delivery2->6.

## Objective
Preserve the exact respective PT3A.7 extractor prefix including all adaptive solar and extractor observations, raw scalar/tile records, inputs and PNGs through942(short) or990(late). Replace extractor terminal STOP with REOPEN_FACTORY only after the second confirmed visual observation and the independent joined policy terminal extractor guard. Same one continuous disposable native child, no save; no new physical input during either settling interval. Continue existing guarded storage, collection and two conveyor construction route, and 900 neutral frames for actual delivery. No gameplay or adapter changes. Short solar schedule fixed in both lanes to isolate extractor timing. Known route, not generalized planning.

Suffix after accepted extractor boundary consists of 49 action windows, 2658 frames, 25 subsequent decisions (including final STOP). Expected short total3600 frames, 3601 scalar/tile rows, 93 PNGs, 49 markers; late3648 frames, 3649 rows, 90 PNGs, 46 markers. These are exact schedule targets conditional on successful guards, not predictions of new suffix screenshots, debits, cargo or stock. First new physical action943/991. Max3696 replay frames, 60 decisions, boot660, wall60s, stall10s, send5s. Extractor settling still bounded1020 frames/32 decisions, 12-frame neutral polls. Native Lua independently checks command order and bounds. No additional placement or recovery actions.

Require exact parent prefix through actual handoff; decisions equal except final STOP becomes REOPEN_FACTORY plus extractor_confirmation=true. Actual dynamic schedule equals accepted prefix plus pinned joined suffix. Retrospective verification uses existing extractor and delivery oracles, including five calibrated retained anchors, each single debit and first later tick, per-stage active counts1/2/3/4/5, generation4, demand/use0/2/2/2/2, store0/0/1/1/1. Final inventory2/1, mode1, active5, generation4, used/demand2, powered extractor, positive monotonic capped storage gain during final900 neutral frames and raw cargo on both belts. Do not require new debit/tick times, cargo counts or stock quantities identical across timings. Exact full within-timing A/B parity mandatory. No claim of arbitrary layout, general autonomy, exact conservation, balance or FPS.

## Publication status and local preflight
New implementation adaptive_extractor_industry.py blob 3d305c430129d0b3b4460a7323e38a769b7d2ce5; new test_adaptive_extractor_industry.py blob b5ad09999bfc1532837c0e7f95f7343b46abec9a. Source composition and schedule arithmetic reviewed; executable local preflight not yet run by orchestrator. Native authorization conditional on all three offline gates passing. Preserve first failure; no local edits or retry. Unrelated untracked art assets may remain untouched.

### Gate 1
```sh
git status --short
git fetch origin playtesting
# merge the exact execution SHA supplied by orchestrator
git rev-parse HEAD
git rev-parse HEAD:tools/playtest/adaptive_extractor_industry.py
git rev-parse HEAD:tools/playtest/test_adaptive_extractor_industry.py
python3 -m py_compile tools/playtest/adaptive_extractor_industry.py tools/playtest/test_adaptive_extractor_industry.py
python3 -m unittest discover -s tools/playtest -v
```
Expected186/186 (180+6). Stop on failure.

### Gate 2
```sh
PARENT="$HOME/Downloads/PT3A7-adaptive-extractor-evidence.zip"
INDUSTRY="$HOME/Downloads/PT3A6-adaptive-industry-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/adaptive_extractor_industry.py fixture "$PARENT" "$INDUSTRY" > "$OUT/fixture.json"
echo "fixture exit=$?"
python3 tools/playtest/adaptive_extractor_industry.py fixture "$PARENT" "$INDUSTRY" > "$OUT/fixture-repeat.json"
echo "repeat exit=$?"
cmp "$OUT/fixture.json" "$OUT/fixture-repeat.json"
sha256sum "$OUT/fixture.json"
python3 - "$OUT/fixture.json" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]))
assert x["status"]=="ADAPTIVE_EXTRACTOR_INDUSTRY_FIXTURE_VALID" and x["native_executed"] is False
assert [(e["timing"],e["handoff"],e["frames"],e["decisions"],e["pngs"]) for e in x["examples"]]==[("short",942,3600,49,93),("late",990,3648,46,90)]
for e in x["examples"]:
    log=e["decision_log"]
    h=[d for d in log if d.get("extractor_confirmation")]
    assert len(h)==1 and h[0]["command"]=="REOPEN_FACTORY" and h[0]["replay_frames"]==e["handoff"] and h[0]["consecutive_confirmations"]==2
    assert log[-1]["command"]=="STOP"
    assert e["old_delivery"]["status"]=="TRANSFER_SEMANTICS_VALID"
print("ADAPTIVE_EXTRACTOR_INDUSTRY_FIXTURE_GATE_PASS")
PY
```
Expected exit0 and byte-identical repetitions; report actual fixture SHA (not yet independently pinned). Actual accepted extractor PNGs plus old joined suffix exemplars, not native shifted-suffix captures.

### Gate 3
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" "$INDUSTRY" tools/playtest/scenarios/rc35e-joined-transfer.json tools/playtest/telemetry/rc35e.joined-transfer.schema.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0; PARENT 176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2; INDUSTRY b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435; template 335b158ea5b68b545cdc10711649c2fb61b1ad234e46067924d411a0082a3577; schema a1f55fac77055fceb27f8eb97ad8c1c02018336e39c0f6c5370d824a629cc0a7. Protocol2 mGBA0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild.

### Gates 4–5 (only after all prior gates pass)
```sh
run_lane() {
  python3 tools/playtest/adaptive_extractor_industry.py run --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --industry "$INDUSTRY" --timing "${1%-*}" --output "$OUT/$1" &&
  python3 tools/playtest/adaptive_extractor_industry.py verify "$PARENT" "$INDUSTRY" --output-root "$OUT" --case "$1"
}
run_lane short-A
```
Expect ADAPTIVE_EXTRACTOR_INDUSTRY_VALID and ADAPTIVE_EXTRACTOR_INDUSTRY_LANE_MATCHED, exit0. Review decision captures for both settling sequences, handoff, downstream construction and actual transfer. Preserve first failure; do not change timing or retry.
```sh
run_lane short-B
# after pass and review
run_lane late-A
# after pass and review
run_lane late-B
```

### Gate 6
```sh
python3 tools/playtest/adaptive_extractor_industry.py verify "$PARENT" "$INDUSTRY" --output-root "$OUT"
echo "variation exit=$?"
sha256sum "$ROM"
git status --short
```
Expected ADAPTIVE_EXTRACTOR_INDUSTRY_VARIATION_MATCHED exit0. Short lanes144 heartbeats, late146; exact native protocol (24+ceil(F/30)); normal exit, reaped, cleanup and no signals/FIFO. Expected combined14496 inputs, 14500 scalar and tile rows each, 366 PNGs, 190 markers. Actual cross-timing cargo and stock need not equal.

## Return packet
Exact HEAD/blobs, full186-test transcript, offline fixture outputs/hash and assertion results, pins, per-lane stdout/exits, individual/combined verifier outputs, allowlisted seed/final-scenario, manifest/environment, inputs/result/report/process, scalar and tile CSV/reports, events, decisions/adaptive-extractor-industry-report, PNGs and ready markers. Report actual downstream debit/tick, power, stock/cargo counts and visual notes; ZIP SHA256. Exclude ROM/save/ELF/native binaries/generated Lua/FIFO/runtime and personal absolute paths. First failure only if any. No gameplay, main, adapter, CI or art changes.
