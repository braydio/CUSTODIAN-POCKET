# PT3A.7 — Bounded adaptive extractor settling (native pilot)

## Parent and scope
[PT3A.6 acceptance](evidence/PT3A6_ACCEPTANCE.json) records the independently audited four-lane industrial evidence archive SHA256 b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435 at execution HEAD 8ca8fc9e04714c68256116fdc64096b6789d848f. Recomputed combined JSON byte-identical; 174 archived tests passed (7.457s); 350 decoded/hash-matched PNGs, 174 markers, 14544 inputs, 14548 scalar and tile rows each. Native delivery 2->6, both belts, five retained anchors. PT3A.6 is accepted, not repeated.

PT3A.7 isolates a second adaptive settling problem rather than extending the fixed route. The accepted short-solar path through extractor press frame888 is immutable. The existing extractor press screenshot at888 still has pre-placement HUD hashes (8/6 inventory and 0/4 power); the frame978 release screenshot has the terminal 3/3, 2/4 hashes. These are real accepted screenshot exemplars, not a prediction of new observation timing. Both extractor timing lanes use the same short-solar prefix to isolate the independent variable.

One continuous disposable native session from the accepted five-step seed. After the single extractor A press, first neutral release is short=6 or late=90 frames, so first observation is894 or978. The same visual extractor terminal guard requires occupied invalid extractor site, unchanged placement cursor, visible inventory3/3, visible power2/4. Two consecutive fresh captures separated by a 12-frame neutral poll are required; unconfirmed/unknown resets streak. Short must exercise an initially unconfirmed observation. Only neutral WAIT_EXTRACTOR or terminal STOP/ABORT is permitted after the press. Independent Lua command-order/budget guard prohibits subsequent industry commands. Maximum1020 replay frames, 32 decisions, boot660, wall30s, stall10s, send deadline5s. No save or second process. Actual frame counts variable; no native prediction.

Separate retrospective validation requires exact input/scalar/tile/image prefix through888, prior decision prefix through882, one debit887, first later tick919, solar anchor retained and extractor anchor transition at887, powered extractor at subsequent tick, stable 3/3 inventory, mode2, active2, gen4, used/demand2, store0; other three anchors remain empty after settle. Independent verifier reconstructs decisions from actual PNGs, validates raw reports and full protocol transcripts, and demands exact within-timing repeatability. Existing joined scenario/schema remain pinned as layout template only; executed schedule separately validated. No storage or conveyor construction in this pilot. Next integration only after acceptance.

## Publication and preflight status
New module adaptive_extractor.py blob 5b775a9f666925fdc48037e5a5e883600ced38b8; test_adaptive_extractor.py blob 6dd3b9b24d41ab9f6c1134761ad084a6b334b424. Actual parent archive inspected, HUD crops and raw anchor transition verified. Source reviewed against existing adaptive industry, extractor policy, tile and native protocol interfaces. This is a newly committed candidate, not a locally executed preflight: the orchestrator cannot clone/run the complete harness in its container. The full suite and fixture gates below are mandatory. Conditional native authorization begins only after all gates 1–3 pass. Do not infer native success from the fixture or run a failed revision.

## Gate 1 — sync and full suite
From isolated playtesting checkout, with unchanged Python/Pillow:
```sh
git status --short
git fetch origin playtesting
# Merge the exact execution commit supplied with the handoff, not a moving ref.
git merge --ff-only origin/playtesting
git rev-parse HEAD
git rev-parse HEAD:tools/playtest/adaptive_extractor.py
git rev-parse HEAD:tools/playtest/test_adaptive_extractor.py
python3 -m py_compile tools/playtest/adaptive_extractor.py tools/playtest/test_adaptive_extractor.py
python3 -m unittest discover -s tools/playtest -v
```
Expected180/180 (174+6), exact blob pins above. Stop on first failure.

## Gate 2 — actual-screen offline fixture
```sh
PARENT="$HOME/Downloads/PT3A6-adaptive-industry-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/adaptive_extractor.py fixture "$PARENT" > "$OUT/fixture.json"
echo "fixture exit=$?"
python3 tools/playtest/adaptive_extractor.py fixture "$PARENT" > "$OUT/fixture-repeat.json"
echo "repeat exit=$?"
cmp "$OUT/fixture.json" "$OUT/fixture-repeat.json"
sha256sum "$OUT/fixture.json"
python3 - "$OUT/fixture.json" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]))
assert x["status"]=="EXTRACTOR_SETTLE_FIXTURE_VALID" and x["native_executed"] is False
assert [(e["timing"],e["frames"],e["decisions"]) for e in x["examples"]]==[("short",942,24),("late",990,21),("short",942,24)]
assert x["exhaustion"]=={"command":"ABORT","frames":1014,"decisions":30}
for e in x["examples"]:
    assert [d["confirmed"] for d in e["suffix"]]==e["sequence"]
    assert e["suffix"][-1]["consecutive_confirmations"]==2
    assert e["suffix"][-1]["command"]=="STOP"
print("EXTRACTOR_FIXTURE_GATE_PASS")
PY
```
Expected exit0, byte-identical repetitions. SHA256 not yet pinned by orchestrator; report actual hash. Synthetic observation sequence explicitly exercises stale/confirmed, late, streak reset, and bounded exhaustion. Synthetic frames942/990 are not required native results.

## Gate 3 — fingerprint pins
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" tools/playtest/scenarios/rc35e-joined-transfer.json tools/playtest/telemetry/rc35e.joined-transfer.schema.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0; parent b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435; template 335b158ea5b68b545cdc10711649c2fb61b1ad234e46067924d411a0082a3577; schema a1f55fac77055fceb27f8eb97ad8c1c02018336e39c0f6c5370d824a629cc0a7. Protocol2 mGBA0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild.

## Gates 4–5 — native lanes, conditional on all prior gates passing
```sh
run_lane() {
  python3 tools/playtest/adaptive_extractor.py run --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --timing "${1%-*}" --output "$OUT/$1" &&
  python3 tools/playtest/adaptive_extractor.py verify "$PARENT" --output-root "$OUT" --case "$1"
}
run_lane short-A
```
Expected ADAPTIVE_EXTRACTOR_VALID and ADAPTIVE_EXTRACTOR_LANE_MATCHED, exit0. Review prefix and extractor decision captures. Short must have an unconfirmed first observation at894, then two consecutive confirmations within budget. Do not force exact timing. First failure preserve evidence, stop, no local edits/retry. After each prior lane passes and visual review:
```sh
run_lane short-B
# after pass
run_lane late-A
# after pass
run_lane late-B
```
Late first observation978; still requires another fresh confirmation. Both use the same solar prefix. Expected active2, carry3/3, gen4, used/demand2, store0; calibrated solar/extractor cells retained, no later placements. No requirement for cross-timing equal final frames or screenshot counts.

## Gate 6 — independent combined verification
```sh
python3 tools/playtest/adaptive_extractor.py verify "$PARENT" --output-root "$OUT"
echo "variation exit=$?"
sha256sum "$ROM"
git status --short
```
Expected ADAPTIVE_EXTRACTOR_VARIATION_MATCHED, exit0. For each lane replay frames F<=1020, scalar and tile rows F+1, screenshots=action windows+1, ready markers=actual decisions<=32, heartbeats=24+ceil(F/30). All four children normal exit, reaped, cleanup, no signals/FIFO. Exact within-pair traces/reports/images. Actual confirmation frames and final frame are recorded.

## Return packet
Execution HEAD and blob pins, 180-test transcript, two fixture statuses/byte equality/hash, runtime pins, all lane stdout/exits, individual/combined verifier outputs. Allowlisted seed/final-scenario, manifest/environment, inputs/result/report/process, scalar/tile CSV, telemetry report/events, decisions/adaptive-extractor-report, actual PNGs and ready markers. Raw tile rows evaluated directly; no full-industry tile-report required. Visual notes and ZIP SHA256. Exclude ROM/save/ELF/native binaries/generated Lua/FIFO/runtime and personal paths. First failure only if any. No gameplay, native adapter, main, CI edits or general autonomy claims.
