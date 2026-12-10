# PT3A.6 — Adaptive solar-to-industry integration

## Parent
[PT3A.5 acceptance](evidence/PT3A5_ACCEPTANCE.json): independently verified 208-member archive SHA256 96a1b561e0eba0ebe161851531f5c33bfa4236656088dc29795453eb27b23de9; 168-test owner transcript, four native lanes, 2568 inputs, 2572 scalar observations, 98 PNGs, 46 markers. Combined recomputed verifier byte-identical. Harvest518, debit585, first later tick617; stale screen618, visible confirmations630/642. Both timing pairs accepted without repeat placement.

## Objective and boundaries
Use the existing adaptive solar planner with 6/42-frame first release and 12-frame neutral polls. On its second consecutive confirmation, independently require the existing joined policy REOPEN_POWER guard before handing off in the same session. No extra physical input after solar press until confirmed. Logical joined action history excludes neutral polls. Continue the existing conditional construction/collection/conveyor route and final 900-frame neutral transfer window. Unsupported visual evidence aborts. Existing accepted modules unchanged. Known route, not generalized site search or independent recovery of later industrial steps.

Both accepted solar prefixes end642; this regression requires exact matching respective inputs, scalar observations, screenshots and decisions through642 (terminal STOP becomes REOPEN_POWER). First new action begins643, six frames earlier than PT3A.4. New suffix is 2994 frames, hence accepted regression target3636. Native suffix exact PNG hashes, debit timing, stock and cargo counts not predicted. No cross-timing trace equality required. Bounds: boot660, max3696 replay frames, 50 decision boundaries, 60s wall, 10s stall, 5s send deadline. One disposable no-save supervised native child per trial.

The exact joined scenario and tile schema remain unchanged, used as a pinned route template for the five calibrated cells. Manifest records tile_route_template_sha256, transport8, timing, and actual final schedule. Independently validate the entire executed schedule against the accepted adaptive prefix plus unchanged joined suffix. Tile oracle uses actual action boundaries, verifies retained calibrated anchors, separate single debits and first subsequent ticks, cargo on both conveyors and positive monotonic capped storage accumulation during the final neutral interval. Additional retrospective aggregate checks require active counts1/2/3/4/5, generation4, used/demand0/2/2/2/2, store0/0/1/1/1 at each construction's first subsequent tick. Final carry2/1, active5, power4/2/2, store1. No diagnostic values enter the policy. No exact conservation, generic isolation, or general autonomy claim.

## Preflight
[Record](evidence/PT3A6_PREFLIGHT.json) pins three exact committed/local blobs. Six new and 39 focused tests passed (0.080s), including legacy tile tests, via minimal pt1 HERE/sha shim. Full174 pending. Offline fixture composes accepted adaptive prefix and older joined suffix screenshots, recomputes old tile report; both timings pass, repeated output byte-identical. Actual generated Lua5.4 with mock emulator, real FIFO/controller passed both 3636-frame schedules, 3637 aligned scalar/tile rows each, 89/86 screenshots and 45/42 decisions. Mock values zero; shifted suffix native execution untested.

## Local execution
From isolated playtesting checkout:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected174/174 (168+6). Stop on first failure.

```sh
PARENT="$HOME/Downloads/PT3A5-adaptive-solar-evidence.zip"
JOINED="$HOME/Downloads/PT3A4-integrated-production-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_adaptive_industry.py "$PARENT" "$JOINED" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
```
Expected ADAPTIVE_INDUSTRY_FIXTURE_VALID, native_executed=false, exit0, SHA256 2b928b586864ce448e94ec53fb04671fe637371f4feabb682cb93d24b83636b7. If your archive filename differs use its actual path with matching SHA.

```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT" "$JOINED" tools/playtest/scenarios/rc35e-joined-transfer.json tools/playtest/telemetry/rc35e.joined-transfer.schema.json
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Pinned runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d; actual linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83; ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1; validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0; PARENT 96a1b561e0eba0ebe161851531f5c33bfa4236656088dc29795453eb27b23de9; JOINED 07dfe4a2dfe9880ec6cf3cbcb2f15ca2dd662715bbd7b8f59319167b398c3485; template 335b158ea5b68b545cdc10711649c2fb61b1ad234e46067924d411a0082a3577; tile schema a1f55fac77055fceb27f8eb97ad8c1c02018336e39c0f6c5370d824a629cc0a7. Protocol2 mGBA0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. No rebuild.

```sh
run_lane() {
  python3 tools/playtest/adaptive_industry.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --timing "${1%-*}" --output "$OUT/$1" &&
  python3 tools/playtest/verify_adaptive_industry.py "$PARENT" "$JOINED" --output-root "$OUT" --case "$1"
}
run_lane short-A
```
Expected ADAPTIVE_INDUSTRY_VALID and ADAPTIVE_INDUSTRY_LANE_MATCHED exit0. Review actual decision captures, especially stale solar, confirmations and transition, actual construction and final line. Each lane expected3636 frames, 146 heartbeats, 3637 scalar and tile rows, short89 PNGs/45 markers and late86 PNGs/42 markers. No local policy/timing changes or retry on first failure. Only after prior lane success and visual review:
```sh
run_lane short-B
# after pass
run_lane late-A
# after pass
run_lane late-B
```
Then:
```sh
python3 tools/playtest/verify_adaptive_industry.py "$PARENT" "$JOINED" --output-root "$OUT"
echo "variation exit=$?"
sha256sum "$ROM"
git status --short
```
Expected ADAPTIVE_INDUSTRY_VARIATION_MATCHED exit0; all four normal exits, reaped, cleanup and no signals/FIFO. Exact within-timing pair parity across traces and reports, exact solar prefixes, verified delivery and new stage aggregate checks. Report actual new debit/tick and cargo/stock observations.

## Return packet
HEAD, 174-test transcript, runtime pins, fixture JSON/hash/exit, per-lane stdout/exits, individual and combined verification outputs. Include allowlisted seed/final-scenario, manifest/environment, inputs/result/report/process, telemetry CSV/report, tile CSV/report, events, decisions/adaptive-industry-report, all PNGs and ready markers. Expected totals14544 inputs, 14548 scalar and tile rows each, 350 PNGs and 174 markers. Visual notes and archive SHA256. Exclude ROM/save/ELF/native binaries/generated Lua/FIFO/runtime and personal absolute paths. First failure only if any. Next broaden settling/route choices rather than extending fixed route. No gameplay, adapter, main edits, or general autonomy claims.
