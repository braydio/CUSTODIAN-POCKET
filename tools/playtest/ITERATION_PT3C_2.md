# PT3C.2 — Metal manufacturing route calibration and repeat verification

PT3C.1 owner-reported capacity pass and factory discovery, corrected [disposition](evidence/PT3C1_DISPOSITION.json) at aeb7547e05578f44e9d80738cd4a7f2c4063e341. Independent archive audit remains pending. No parent native rerun. Scope: RC35E, fresh disposable world, exact accepted short-A production prefix (3600 frames), legal buttons only. A local route-authoring agent uses actual visible captures, and exact source if available, to select additional legal inputs. No hidden telemetry fed into automated action policy, no memory writes, personal saves, arbitrary Lua, gameplay/main/CI changes. Diagnostic trace retrospective only. This is agent-assisted route calibration and fixed replay, not a committed pre-calibrated autonomous manufacturing policy. The exact new route cannot be pinned until the local captures establish it.

## Gate 1 — source and tests
Use isolated playtesting checkout. Fast-forward to orchestrator-supplied exact HEAD, verify it and all source/test/doc blob pins. Preserve unrelated files.
```bash
set -euo pipefail
git status --short
test "$(git branch --show-current)" = playtesting
git fetch origin playtesting
# git merge --ff-only <exact orchestrator HEAD>
git rev-parse HEAD
test "$(git rev-parse HEAD:tools/playtest/manufacturing_lab.py)" = 24e329089cfe553a019b9c7af33ad09e229c762a
test "$(git rev-parse HEAD:tools/playtest/test_manufacturing_lab.py)" = add09abbf78705cebb602bbf7c8de6c55c3761cb
OUT="$(mktemp -d)"
python3 -m py_compile tools/playtest/manufacturing_lab.py tools/playtest/test_manufacturing_lab.py
python3 -m unittest discover -s tools/playtest -v 2>&1 | tee "$OUT/unit-tests.txt"
```
Expected 224/224 tests (216+8). New suite not executed by orchestrator; stop on harness failure.

## Gate 2 — parent fingerprints and runtime
```bash
EVIDENCE="$HOME/Downloads/PT3A8-adaptive-extractor-industry-evidence.zip"
PARENT="$HOME/Downloads/PT3A7-adaptive-extractor-evidence.zip"
INDUSTRY="$HOME/Downloads/PT3A6-adaptive-industry-evidence.zip"
PACKET="$HOME/Downloads/PT3C1-industrial-probe-evidence.zip"
sha256sum "$EVIDENCE" "$PARENT" "$INDUSTRY" "$PACKET"
python3 tools/playtest/manufacturing_lab.py preflight --evidence "$EVIDENCE" --parent "$PARENT" --industry "$INDUSTRY" --packet "$PACKET" --output "$OUT/preflight" | tee "$OUT/preflight.txt"
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" tools/playtest/scenarios/rc35e-joined-transfer.json tools/playtest/telemetry/rc35e.joined-transfer.schema.json
ldd "$RUNNER"
ffmpeg -version
ffprobe -version
df -h "$OUT"
```
Archive SHA256s: c78371cc448600345ab920f0b7e299b6c6a6b0f8ebe6ca74991d3a5d11506874; 176d020c017c62a5abf2d7c0a18a5cba18a9c5777f59ae3039420d0515cdb6f2; b0e369eaf15ca823bb3f4ae6df1ddd9a3e0a0b204957889cf37af285ca7bb435; 6ca0ec9d59997e66b49898bd386aa7e183b223a0d815c883f617f0dc26b2f0f7. Use actual corrected archive filename. Preflight expected MANUFACTURING_PREFLIGHT_VALID, native_executed=false, both exact regenerated PT3C.1 scenario hashes (capacity fb30135c5961f68ef8d2ef4903f2f8d3dc403a51edb4cae03e4781e0c1b976cb; factory 70a705f850f800e10bed623dec2e041820e650ca18e9d0f3e08cbf9c6316f66a); verifies both prior video digests but does not decode them. Runtime pins unchanged, including linked core, exact RC35E ROM and validation. FFmpeg/ffprobe libx264. Minimum 3 GiB free for each final recording.

## Gate 3 — local source/visual calibration and candidate plan
If exact RC35E standalone source ZIP is available locally, verify before inspecting:
```bash
SOURCE="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e-source.zip"
python3 tools/playtest/manufacturing_lab.py source --source "$SOURCE" --output "$OUT/source"
```
Use actual path if different. Required source ZIP d10524754599d896e618ad85a40118bb1e01963b57a7711c85736c4a651fd51e; game.c eb3ea74c6ce1da53bd0619e49999b9fbaaf77490b4c66abcb41d98a83e6c1961. Read-only extraction of named source texts, no build/run of source. If source unavailable, use visible captures and explicitly label anchor/recipe semantics visually calibrated or unconfirmed; no guessed kind accepted as semantic proof. Consult accepted factory images and short-A final screenshot. Initial metal candidate: legitimate exploration reward (historical manual lists Scrap Field Cache at 24,59, not independently confirmed RC35E), or other actual in-game acquisition path; no injected resources. Existing generation4/demand2, reported fabricator demand3, plan second solar for generation8. Establish exact cost, placement anchor x/y and kind from verified source or visually corroborated diagnostic observation. Do not assume a menu recipe is a construction price. If no plausible route/kind can be established, return concrete blocker and source/capture evidence.

Plan JSON outside repository: {"schema":1,"fabricator":{"x":<integer>,"y":<integer>,"kind":<integer>},"phases":[{"name":"acquire","steps":[{"frames":6,"keys":["SELECT"]},{"frames":30,"keys":[]}]}]}. Example keys are format illustration only, not an acquisition route; replace with actual legal route. Required phase order acquire, solar, build, insert, observe, collect. Each phase ends released; observe exclusively neutral >=300 frames. Plan may contain a prefix of phases during discovery. Prefix is appended automatically, never include the 3600-frame baseline again. Max 18000 total frames, 200 total steps, max3600 per step. Only standard GBA key names; no opposite direction or arbitrary scripts. Choose a new clear anchor and verify it using source/captures. Local agent may author and revise plan in scratch based on actual screenshot feedback, keeping every plan and result. No human gameplay required if local agent can author route; no automatic generalized planner claim. Up to eight separately named discovery runs, no retries on harness failure. Stop when a complete candidate passes or discovery budget exhausted.

```bash
PLAN="$OUT/plan.json"
# Write actual plan JSON in scratch; preserve each earlier version.
discover() {
  env -u DISPLAY -u WAYLAND_DISPLAY python3 tools/playtest/manufacturing_lab.py discover --evidence "$EVIDENCE" --plan "$PLAN" --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --root "$OUT/native" --case "$1" 2>&1 | tee "$OUT/$1.txt"
}
discover discovery-01
```
Use distinct discovery-02..08 only for genuinely changed legal route hypotheses based on observed gameplay. No repeated unchanged run to hide failure. Each discovery retains dense scalar/original tile/target fabricator raw trace and checkpoint PNGs, not full video, to reduce disk. Native wall180s, stall20s, boot660, budget exact planned length. Review phase boundary captures. Diagnostic report MANUFACTURING_EVIDENCE_VALID means valid trace only. MANUFACTURING_ROUTE_DISCOVERY is partial plan; MANUFACTURING_OBJECTIVE_NOT_CONFIRMED is valid negative gameplay result. Required candidate MANUFACTURING_TRACE_CANDIDATE_PASS with all phase checks true: acquire carried metal; generation >=8 with additional structure; empty target becomes new powered fabricator, demand increases3, adequate generation, output initially0; carried scrap debit >=2 and input buffer rise; >=300-frame neutral output growth with sampled input/output ratio2:1 and stable carried inventory/powered anchor; collection reduces output and increases carried metal by same positive amount. Visual review of actual menu selection, build, insert, inspect/production and collect required for semantics. The oracle is deliberately conservative; if actual source contradicts recipe or sampling assumptions, report it as a finding, do not change implementation locally. This is not exact general conservation. Discovery failure is not falsely recorded as success.

## Gate 4 — frozen final A/B
Only if full discovery candidate passes and actual screenshots support metal production; freeze exact canonical plan from the successful discovery directory, using that plan for both recorded runs.
```bash
# Set SUCCESS to the actual passing discovery case, e.g. discovery-03.
PLAN="$OUT/native/$SUCCESS/plan.json"
sha256sum "$PLAN"
final_lane() {
  env -u DISPLAY -u WAYLAND_DISPLAY python3 tools/playtest/manufacturing_lab.py final --evidence "$EVIDENCE" --plan "$PLAN" --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --root "$OUT/native" --case "$1" 2>&1 | tee "$OUT/$1.txt"
}
final_lane final-A
# Check candidate pass, visual outcome, available disk; only then:
final_lane final-B
```
Both must be MANUFACTURING_EVIDENCE_VALID and MANUFACTURING_TRACE_CANDIDATE_PASS. Final captures all frames and encodes silent H264 480x320 exact 262144/4389 rate; full decode; original short-A 3600-frame prefix parity; exact source ROM unchanged. Frame counts/heartbeats depend on frozen plan, not invented in advance. Keep raw full-frame PNGs locally. Stop on first failed gate; return valid negative findings with traces instead of forcing a pass.

## Gate 5 — independent local repeat verification
```bash
python3 tools/playtest/manufacturing_lab.py verify --evidence "$EVIDENCE" --root "$OUT/native" | tee "$OUT/verify.json"
sha256sum "$ROM"
git status --short
```
Expected MANUFACTURING_REPEAT_EVIDENCE_MATCHED and finding MANUFACTURING_TRACE_CANDIDATE_PASS. Exact plan hash, input/scalar/tile/fabricator CSV hashes and all native framebuffer hashes across A/B. Recomputes outcome and verifies video probe and hash; not a second decode. Semantic acceptance needs actual reviewed evidence and source/visual anchor identification. No claim of independent audit here.

## Return
PT3C2-metal-manufacturing-evidence.zip: source pins and 224-test transcript; preflight/runtime receipts; optional verified source receipt plus relevant short source excerpts (no entire source); all discovery plans/scenarios and reports/checkpoint captures, especially first failure; frozen plan SHA256; final A/B manifests/input/telemetry/tiles/fabricator traces, process/replay/event reports, frame indexes, normal checkpoint PNGs, both MP4s and hashes, combined verifier, phase boundary visual review and actual measured construction cost/recipe/power/initial metal path, final ROM hash/status. If no passing candidate, return discovery packet and exact blocking observation; do not run finals. Exclude ROM/save/ELF/binaries/generated Lua/FIFO/runtime dirs and personal paths. Keep raw frames locally. No repeated browser upload attempts if inaccessible. No next milestone until actual finding is reported.
