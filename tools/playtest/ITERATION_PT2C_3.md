# PT2C.3 — First native screen-driven selection (verified prefix replay)

## Parent
PT2C.2 accepted: [acceptance](evidence/PT2C2_ACCEPTANCE.json). Owner reports 108 tests, Pillow 13.0.0, all menu projection hashes and four failed-selection WAIT checks matching preflight. No fresh native run or new archive was needed for that milestone.

## Architecture and scope
PT2C.3 executes the first bounded screen-driven selection objective with the existing accepted Protocol 2 adapter. It intentionally uses deterministic fresh prefix replays, not one continuous emulator session. This avoids introducing an untested pause/command channel or rebuilding the native adapter for the first feedback gate. The scripted seed stops after the accepted 38 steps / 816 frames at the Factory catalogue with Extractor highlighted. No Storage navigation/selection/placement suffix is scripted. After each complete native run the latest screenshot is decoded by menu_perception; only the current menu view and prior executed selection commands are passed to storage_policy. The coordinator validates the bounded recommendation, appends the selected key hold/release or neutral wait, and starts a fresh no-save replay of the expanded prefix. It verifies every previous input, scalar sample and PNG boundary against the prior run; the initial seed is compared with the accepted PT2A.2 archive. A mismatch fails closed before the next policy call.

The policy may issue RIGHT once and A once, with 18 held and 30 neutral frames each. A is accepted only for visibly highlighted, Ready Storage after RIGHT. WAIT appends 30 neutral frames, at most two waits; stop after at most five stages (972 maximum frames in a single expanded prefix), never repeat an issued command. Each native stage has up to 20 seconds wall and 10 seconds stall, with a 120-second overall coordinator deadline checked before each stage and before acceptance. Existing supervised native process cleanup retained. This is bounded by the existing watchdog, not an OS process sandbox. Trusted Python modules run in one process; policy API receives no diagnostics or future labels, but this does not prove adversarial process isolation. No savestates, memory writes, additional placement or persistent save backing.

Separate retrospective sampled scalar check after visible selection requires all observations from frame 816 onward to retain mode 2, 3 scrap/3 stone, active_count 2, store 0, power generation 4/demand 2/used 2. This confirms no observed additional construction/material debit on this route, not universal state equality. Visible tool selection is not placement success. The seed itself is scripted gameplay, and no autonomous campaign claim is made.

## Preflight
[evidence/PT2C3_PREFLIGHT.json](evidence/PT2C3_PREFLIGHT.json) records exact tested module blobs. Ten new tests passed (0.094s): successful decision loop, bounded neutral waits, repeat suppression, input/scalar/PNG divergence refusal, unaffordable refusal, invalid recommendation, placement oracle, false success, stale capture and CLI forwarding. Offline fixture helper uses actual accepted PNGs/input/scalar rows, reconstructs truncated scratch run evidence and simulated completion records, then calls the real ingestion and decision code. Repeated stdout identical, SHA-256 3496a0fc06baae73e6c874d34dcc78af0b798fe71b7fc1f1eb2c4b1a0bec9edd. This is mock-stage validation; it does not execute the native launcher. Isolated dependency shim for pt1 HERE/sha only. Full 118-test suite, production execute path and native runtime gate pending.

## Gate 1 — offline
From isolated playtesting checkout:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -c 'import PIL; print(PIL.__version__)'
python3 -m unittest discover -s tools/playtest -v
```
Expected 118 tests (108 + ten new). Stop on error; keep current Python/Pillow environment.

```sh
PARENT="$HOME/Downloads/PT2A2-paced-economy-evidence.zip"
OUT="$(mktemp -d)"
python3 tools/playtest/verify_selection_replay.py "$PARENT" > "$OUT/fixture.json"
echo "fixture exit=$?"
sha256sum "$OUT/fixture.json"
cat "$OUT/fixture.json"
```
Expected SELECTION_REPLAY_FIXTURE_VALID, exit 0, native_executed=false and exact stdout hash above. Existing parent SHA256 0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971; no substitutions. The fixture is separate from native execution and not part of a native packet.

## Gate 2 — pin runtime
```sh
RUNNER="$HOME/Projects/mgba-pt1-protocol2-build/pt1-headless"
ROM="$HOME/Downloads/CUSTODIAN-GBA-v1.0.0-rc35e.gba"
VAL=tools/playtest/baselines/rc35e.validation.json
"$RUNNER" --version
sha256sum "$RUNNER" "$ROM" "$VAL" "$PARENT"
ldd "$RUNNER"
find "$HOME/Projects/mgba-pt1-protocol2-build" -type f -name 'libmgba.so*' -exec sha256sum {} +
```
Expected runner 3f648602c0ca2b8f3867e4487a8b043dcc517734050f12c50029b8f8e8ccc29d, linked core 816fba6b648c710b941035b784ce5fa7dd58016527538e29eba822d37d241a83, ROM 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1, validation 6d870d2e839736b11cd99a6bfc48b91473c905f0dfec51c567c4ce924543cff0. Protocol 2 source 26b7884bc25a5933960f3cdcd98bac1ae14d42e2. Verify actual linked core, not merely any library in build tree. Stop on mismatch; no rebuild needed.

## Gate 3 — native decision trial A
```sh
python3 tools/playtest/selection_loop.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/A"
echo "selection A exit=$?"
```
The CLI prints the fresh pt2c3- root and each stage's pt1- directory. Expected STORAGE_SELECTION_VALID, exit 0. Each stage uses the unchanged native runner, independently ingested scalar evidence and fresh screenshot. Predeclared expected path:
- stage 1: 816 replay frames / 817 observations / 39 PNGs / 52 heartbeats, exact parent prefix. Visible Factory/Extractor -> RIGHT.
- stage 2: 864 frames / 865 observations / 41 PNGs / 53 heartbeats, entire stage-1 prefix matches. Visible Factory/Storage/Ready -> A.
- stage 3: 912 frames / 913 observations / 43 PNGs / 55 heartbeats, entire stage-2 prefix matches. Visible Storage placement tool / invalid site -> SELECTED, no keys. Stop.
All stages boot 660, origin 660, final stage final absolute frame 1571. Total 2592 replay frames across the three fresh sessions; no waits expected. Check actual screenshots at the three decision boundaries. Final sampled oracle values above. Compare selection-report.json against fixture selection; same known seed/suffix is a narrow deterministic acceptance target. If additional waits, unexpected decision, failure, nonmatching trace, or other divergence occurs, preserve first trial and return before B; do not override the policy or rerun to force a pass.
```sh
python3 - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
roots=list((p/"A").glob("pt2c3-*"))
assert len(roots)==1
a=roots[0]
expected=json.loads((p/"fixture.json").read_text())["selection"]
actual=json.loads((a/"selection-report.json").read_text())
assert actual==expected,(actual,expected)
print("native A matches predeclared decision and outcome fixture", a.name)
PY
echo "A decision gate exit=$?"
```
Only after all gates pass, execute B independently:
```sh
python3 tools/playtest/selection_loop.py --runner "$RUNNER" --rom "$ROM" --validation "$VAL" --parent "$PARENT" --output "$OUT/B"
echo "selection B exit=$?"
```

## Gate 4 — A/B repeatability
```sh
python3 - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]); roots=[]
for name in ("A","B"):
    r=list((p/name).glob("pt2c3-*"));assert len(r)==1;roots.append(r[0])
a,b=roots
fixture=json.loads((p/"fixture.json").read_text())["selection"]
for r in roots:
    assert json.loads((r/"selection-report.json").read_text())==fixture
for name in ("decisions.json","selection-report.json"):
    assert (a/name).read_bytes()==(b/name).read_bytes(),name
for stage in range(1,4):
    dirs=[]
    for r in roots:
        s=list((r/f"stage-{stage:02d}").glob("pt1-*"));assert len(s)==1;dirs.append(s[0])
    x,y=dirs
    for name in ("inputs.csv","telemetry.csv","telemetry-report.json","events.json"):
        assert (x/name).read_bytes()==(y/name).read_bytes(),(stage,name)
    assert json.loads((x/"report.json").read_text())["screenshots"]==json.loads((y/"report.json").read_text())["screenshots"]
    print("matched stage",stage)
print("STORAGE_SELECTION_PAIR_MATCHED")
PY
echo "pair gate exit=$?"
sha256sum "$ROM"
git status --short
```
Expected STORAGE_SELECTION_PAIR_MATCHED, exit 0. No exact all-state or performance claim.

## Return packet
HEAD, 118-test transcript, pinned fingerprints, offline fixture JSON/hash and exit, native A/B stdout/exits, both selection-report.json and decisions.json, all six stage scenario.json files, per-stage allowlisted manifest/environment/inputs/result/report/runner-report/telemetry CSV+report/events and PNGs, comparison results and visual inspection notes. ZIP only allowlisted files; exclude ROM, save, source archive, ELF, native binaries, generated Lua/runtime directories; redact personal absolute paths in transcript copies. Expected six runs / 246 PNGs, 5184 replay inputs and 5190 scalar observations in successful two-trial packet. If a gate fails, return first partial evidence only. No gameplay/main changes.

Next: persistent interactive session transport, with independent watchdog and bounded command/observation handshakes, before claiming continuous live control; expand visible menu/cursor/placement verification and objective-directed industrial scenarios. PT2C.3 only establishes selection through actual conditional native inputs in deterministic prefix replays. General menu recognition, adversarial policy-process isolation, active raids, research/battery behavior, broad autonomy and balance remain outstanding.
