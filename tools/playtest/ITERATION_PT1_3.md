# PT1.3 — RC35E intake and PT2A read-only telemetry pilot

## Protocol-2 transport correction (2026-12-10; supersedes previous runner-reuse instruction)
Owner reports the 44-test gate passed, both exact RC35E artifacts verified, but cinematic run stopped at 211/480 frames with PROTOCOL_ERROR, SIGTERM, native exit 6, cleanup marker and reaped child. The reported attachment PT1_3-intro-failure.zip was not accessible to the orchestrator; reattach it for independent review. See [failure record](evidence/PT1_3_INTRO_PROTOCOL_FAILURE.json). Confirmed source design merged native stderr heartbeat records with mGBA stdout/stderr diagnostics; mixed DMA logging is a plausible explanation, not a verified exact line. Fix is a separate inherited POSIX pipe (PT1_PROTOCOL_FD), one bounded native write per record, independent strict validation and evidence field process.protocol_output. Diagnostic stdout/stderr remain captured in process.output and retain 64KiB cap; protocol capture capped at 128KiB. No relaxed frame checks, log suppression, timeout increase or gameplay changes. Protocol version 2 required by launcher; v1 rejected. Three added tests cover interleaved diagnostics/fake heartbeat, log-only fake completion, truncated records; synthetic timeouts widened only to avoid startup false negatives and now assert intended fault heartbeat. All 12 affected supervisor tests passed (12.700s) in isolated Git-blob-matched harness with launcher disposition extracted; not full suite/native validation. Expected full local tests: 47. The accepted upstream commit and ROM remain unchanged; native adapter must be rebuilt.

From isolated checkout, fast-forward and run the full 47-test suite. Preserve accepted v1 runner and build using a new unused directory:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
SRC="$HOME/Projects/mgba-pt1-0.10.5"
BUILD="$HOME/Projects/mgba-pt1-protocol2-build"
git -C "$SRC" rev-parse HEAD
git -C "$SRC" status --short
cmake -S tools/playtest/headless -B "$BUILD" -DMGBA_SOURCE="$SRC" -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build "$BUILD" --target pt1-headless -j2
RUNNER="$BUILD/pt1-headless"
"$RUNNER" --version
sha256sum "$RUNNER"
ldd "$RUNNER"
find "$BUILD" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Version must be `PT1 headless mGBA 0.10.5 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2 protocol 2`. Record new runner/core hashes; do not require previous binary fingerprints. Stop on build/test failure. Revalidate the existing historical control before resuming the cinematic gate:
```sh
ROM34="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc34c3.gba"
VAL34=tools/playtest/baselines/rc34c3.validation.json
SMOKE34=tools/playtest/scenarios/rc34c3-gameplay-smoke.json
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM34" --validation "$VAL34" --scenario "$SMOKE34"
echo "control exit=$?"
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM34" --validation "$VAL34" --scenario "$SMOKE34" --budget 30
echo "budget exit=$?"
```
Expect historical control COMPLETED, 611 frames/13 PNGs/29 heartbeats, no signals, cleanup/reaped, matching all 13 prior no-save hashes; short budget FRAME_BUDGET_EXHAUSTED, child exit 5/wrapper 1, 30 frames, cleanup/reaped. Both protocol_version=2; all progress and cleanup records in protocol_output, not interpreted from output. If either gate fails, preserve logs. Then resume original RC35E cinematic with the new RUNNER (180 boot/480 replay frames, 24 heartbeats, 4 PNGs; final title screen). Original control/A/B and semantic/noninterference gates unchanged. No native RC35E acceptance until evidence. Return historical transport regression evidence as well as original PT1.3 packet; include raw process.protocol_output and output in runner reports. If the original mixed-stream failure ZIP becomes available, attach it alongside new packet. Do not rerun failed gate with altered evidence or weakened checks.


## Generator hotfix (2026-12-10)
Original handoff d841887 failed at the offline gate: 39/43 passed, four errors from Python consuming Lua's integer format placeholder. See [verified failure record](evidence/PT1_3_INITIAL_FAILURE.json). Fix uses an f-string only for the variable index and adds a seventh telemetry test checking every emitted format expression and memory-read address. Orchestrator ran all seven telemetry tests using exact Git-blob-matched sources and schema with a minimal pt1 HERE/sha shim; also executed generated replay via Lua 5.4 mock emulator API (32 scalar reads, two aligned rows, normal completion). Not a full-suite or native mGBA result. Fetch corrected branch, run all 44 tests, then resume original RC35E intake gates below. Native runner, core, ROM, memory map, scenario and acceptance criteria unchanged.

## Disposition and exact inputs
PT1.1, PT1.2A and PT1.2B (all slices) are accepted within documented scopes. PT1.2B.2B acceptance: evidence/PT1_2B2B_ACCEPTANCE.json, independently reviewed archive fd54f8690f7bc84f2209f59c7ed9cbb8944a396abf1b6a3b6b52df4cd1e78eba. 36 tests, three complete native runs (611+971+380 frames), matching 13 no-save PNGs, visible save/Continue/cold-load, 60-frame suspended idle case terminated by SIGKILL and reaped. Omitted save/ROM/executable hashes are local records; no full persistence or gameplay claim. Retain unknown sector-size erase messages for PT3D. No raw archive committed.

Gameplay main inspected at ad7fb7b4767e94faec060bb9b536b27fc261941b, README and release records designate RC35E Equipment and Combat as current candidate, RC35F next. Pin manifest at baselines/rc35e.validation.json; do not rebase or assume future main HEAD changes this test target. Orchestrator recovered and hashed the exact standalone ROM and source from owner's artifact library, and built packed source in a fresh isolated directory. Source SHA256 d10524754599d896e618ad85a40118bb1e01963b57a7711c85736c4a651fd51e; ROM SHA256 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1, 16MiB, CRC32 f808a8a4, header revision 39. Rebuild byte-identical. ELF SHA256 7e0d144d8415de6327d5bddd8697a2577d02dd40146462b7dc387caafff3fc5e; scalar map derived with nm -S --defined-only and checked against game.c/hostile.h/persistence.h. Compiler/linker recorded in telemetry/rc35e.schema.json. No gameplay edits. Historical RC34C.3 remains a separate accepted control. RC35E v39 flash/persistence is NOT tested here; use no-save, no personal saves. Do not substitute another ROM or symbol map.

## Implementation and scope
- Cinematic sample scenario starts at 180 boot frames and observes 480 idle replay frames (4 screenshots). Source Fracture intro has 540 refresh deadline, A/Start skip, and release title after reset. No claim of complete animation/audio/timing from four samples.
- RC35E smoke uses 660 fixed boot frames to allow natural cinematic completion; then same 611-frame legal input progression with clearer held-B-heavy label. Visual world entry required, not just replay completion.
- Optional --telemetry inserts a local read-only hook at existing screenshot boundaries in the generated Lua; default replay unchanged. Sixteen aligned 32-bit IWRAM scalars, exact ROM SHA/CRC, signedness, limits, source+ELF hash, schema fingerprint recorded; emu:read32 only for these addresses. No memory writes, hidden progress, savestates or policy access. Read at initial boundary and after each labeled action. No arbitrary memory/schema CLI; wrong ROM refuses before launching. No flash in telemetry pilot. Diagnostic raw state is not fair player-visible information.
- telemetry.csv rows contain checkpoint, relative frame, actual emulator frame and decoded scalars. telemetry-report.json validates identity, row count, labels, aligned frames and field bounds. Wrapper cannot claim complete if observation report invalid. Structural success does not certify semantic interpretation, internal-state determinism or gameplay. Visual checks are required. No native C changes, reuse existing runner and linked core.

## Owner execution
Fetch only within isolated playtesting clone:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 47 tests (44 prior + 3 protocol regression tests). Follow protocol-2 rebuild and historical control instructions above before current-release runs. Stop on failure. Set the new runner path:
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
"$RUNNER" --version
sha256sum "$RUNNER"
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
SMOKE=tools/playtest/scenarios/rc35e-gameplay-smoke.json
INTRO=tools/playtest/scenarios/rc35e-fracture-observe.json
sha256sum "$ROM"
```
Runner must report protocol 2 with the exact pinned upstream source commit; record its new binary and linked-core fingerprints. ROM exact hash above. If missing, use verified artifact download from orchestration chat. Stop on mismatch; no silent substitute. Keep independent no-save runtime.

1. Cinematic sample (no telemetry; no changes to gameplay):
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$INTRO" --boot-frames 180
echo "intro exit=$?"
```
Expected 480 frames/4 PNGs; inspect actual opening visuals and final title. If not at title after 660 total emulator frames, preserve evidence and report. No quantified cinematic quality or native audio claim.

2. Current candidate control without instrumentation:
```sh
python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SMOKE" --boot-frames 660
echo "RC35E control exit=$?"
```
Expected 611/13 PNGs, first emulator frame 660, normal cleanup, reference unchanged. Visually confirm correct title RC35E, new-world confirmation, world entry, walking/sprint/attack and recovery. If menu/scene timing differs, stop and report. This is a basic smoke, not RC35E equipment/ranged targeting acceptance.

3. Two instrumented replays using exact same boot/schedule:
```sh
for trial in A B; do
  python3 tools/playtest/run_headless.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --scenario "$SMOKE" --boot-frames 660 --telemetry
  echo "telemetry $trial exit=$?"
done
```
Expected completion, 611 frames/13 PNGs and 13 valid telemetry rows (including initial), identical schema/ELF identities. No telemetry in no-observation control. Set C, A, B to printed run dirs for uninstrumented control and two instrumented trials:
```sh
C="/path/to/control"
A="/path/to/observed-a"
B="/path/to/observed-b"
python3 tools/playtest/compare_runs.py "$A" "$B" --strict-frame-origin > pt13-comparison.json
echo "strict exit=$?"
cmp "$A/telemetry.csv" "$B/telemetry.csv"
echo "scalar trace compare exit=$?"
python3 - "$C" "$A" "$B" <<'PY'
import json,sys
from pathlib import Path
runs=[Path(x) for x in sys.argv[1:]]
reports=[json.loads((p/"report.json").read_text()) for p in runs]
print("control/instrumented screenshot hashes equal:", all(r["screenshots"]==reports[0]["screenshots"] for r in reports))
print("input trace bytes equal:", all((p/"inputs.csv").read_bytes()==(runs[0]/"inputs.csv").read_bytes() for p in runs))
for p in runs[1:]:
    r=json.loads((p/"telemetry-report.json").read_text())
    print(r["status"],len(r["observations"]),r["errors"])
    for row in r["observations"]:
        print(row)
PY
sha256sum "$ROM"
```
Strict comparator expected MATCHED_BOUNDARIES only for A vs B. C vs A/B intentionally differ in engine hash; compare screenshots/inputs separately as instrumentation noninterference check. Exact byte equality of sampled scalars is expected between A/B with fixed boot, not proof of whole-state equality. Source reset predicts title mode=0, px=504, py=1544, hp=100, stamina=100, inventory 8 scrap/8 stone/0 metal/0 components, tick=0, world_clock=0. At confirmation expect mode=0/menu_confirm=1; after wait_for_world expect mode=1, tick and world_clock advancing during play. Check x/y movement, dir, attack_kind, locomotion, stamina against captures and preceding actions (collision can limit displacement; held-B checkpoint may be in recovery depending cadence). Report actual values; no invented speed thresholds. If out-of-range, mismatch, or absent observations stop and preserve evidence; don't edit addresses or logs to pass.

## Return and next step
Return HEAD, 47-test transcript, runner/core/ROM hashes, intro/control/A/B manifests/environment/inputs/result/reports/runner-reports/raw PNGs; A/B telemetry.csv and telemetry-report.json; strict comparison and scalar trace comparison output/exit; cross-engine screenshot/input comparison; visual title/intro/world assessment and source-vs-observed reset/movement/attack findings. Use allowlist; no ROM, save, ELF, generated Lua, BIOS, executable or runtime directories in evidence; redact local paths. Include archive SHA. If a gate fails, stop and return first failure. PT1.3 accepted only after current ROM actually reaches gameplay, historical control remains preserved, repeatability and instrumentation noninterference established. PT2A pilot acceptance limited to version-bound checkpoint scalars validated against source and observations. Next PT2A/B: expand observation contract to periodic sampling, events, inventory/power/target/raid information and fair perception separation; live state-driven control still deferred until semantic validation. Keep current gameplay development nonblocking.
