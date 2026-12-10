# PT1.1 — repeatable native control

State: implementation ready for local validation; not accepted. Historical control RC34C.3, prior archive evidence 611/611 headless frames after first-frame fix. main has advanced to RC35E; use historical control to isolate harness changes. No ROM, game source, artwork or main modification. No rebase required.

## Owner execution
From the existing dedicated playtesting worktree (not gameplay checkout), check git status and avoid overwriting local work. Fetch and inspect; if clean and based on origin/playtesting, fast-forward:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
If the fast-forward fails, report the divergence; don't reset or force. Six unit tests expected: two original + four comparator. The orchestrator has not run them locally in this environment.

Use the original RC34C.3 ROM (not RC35E); expected SHA-256 0804537776459eaf1e440e4c6bb31e01bd9d8cab6fcae877a03f47232de25085. If unavailable, report that; don't fake a substitute control. The pinned manifest is tools/playtest/baselines/rc34c3.validation.json. Prepare twice:
```sh
ROM="/absolute/path/to/your/RC34C3.gba"
for trial in A B; do
  python3 tools/playtest/pt1.py prepare --rom "$ROM" --validation tools/playtest/baselines/rc34c3.validation.json --scenario tools/playtest/scenarios/rc34c3-gameplay-smoke.json
done
```
Record the two printed run directories. Both are fresh, no --save. Run each separately using the same headless mGBA 0.10.5 runner and fresh config/start trigger as the archived successful replay. Its exact launcher/build command was not in the archive; return the actual command, version and source/build provenance. If unavailable, use documented Qt route (separate emulator session, pause at same starting screen/frame, load run.lua, resume); label Qt separately. Exact first emulator frame must agree for comparison. Do not touch physical controls or reuse the same run directory. Watchdog: stop after 60 seconds without progress or 180 seconds wall time total per 611-frame replay; close disposable session, report timeout as failure, preserve partial artifacts. Never load the original ROM/save in test session.

For both runs add environment.json in the run directory, using actual values (not literal example placeholders):
```json
{
  "emulator_version": "0.10.5",
  "frontend": "headless",
  "runner_id": "actual build or executable identity",
  "bios": "actual BIOS mode and hash if applicable",
  "settings_id": "actual identical config identity",
  "start_screen": "actual initial screen",
  "start_trigger": "actual script loading trigger"
}
```
Keep values identical only if facts match; don't conceal differences. Avoid personal paths or secrets. Record exact runner invocation in local notes. Set variables to real run directories:
```sh
A="/path/to/first/run"
B="/path/to/second/run"
python3 tools/playtest/pt1.py report "$A"
python3 tools/playtest/pt1.py report "$B"
python3 tools/playtest/compare_runs.py "$A" "$B" > "$A/comparison.json"
echo "comparison exit=$?"
cat "$A/comparison.json"
```
Comparator revalidates raw run reports, identical schedule, ROM/manifest/engine/save identity, environment and first emulator frame. Exit 0 MATCHED_BOUNDARIES; 1 DIVERGED; 2 INCOMPARABLE; 3 INVALID_EVIDENCE. Matching PNG byte hashes are boundary-level evidence, not whole-state determinism; different encoding can produce DIVERGED without a gameplay change. No gameplay acceptance inferred. Visual review world entry, movement, sprint and punch separately; do not infer quantitative speed. No native audio, save or FPS acceptance.

## Return packet
Provide branch HEAD, unit-test output/exit, actual emulator/runner version and invocation (redact personal paths), two report.json files, comparison.json/exit, two manifests, environment.json, result.txt, inputs.csv, raw checkpoint PNGs for each (13 expected), and any console errors. If too large, attach a ZIP of those exact files in two folders; no ROM, save, BIOS or executable. Mention initial screen and whether actual gameplay appeared. Stop and report first blocker if no valid run. Next iteration: PT1.2 runner reproducibility/cleanup on evidence, then PT1.3 current-release intake. If control diverges, isolate it first.
