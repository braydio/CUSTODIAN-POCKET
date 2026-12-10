# PT1.1B — relative-frame repeatability

## Evidence disposition (owner report, 2026-12-10)
At 4ee67f4807880a8006388fc46ac8ea6b1f9fe94a: all 10 offline tests passed (exit 0, 0.649 s). Exact RC34C.3 ROM SHA-256 0804537776459eaf1e440e4c6bb31e01bd9d8cab6fcae877a03f47232de25085. mGBA Qt 0.10.5, binary SHA-256 baec0077fe4d87305b40ed70ff5fe4ff2ff255ca555c3549b7e9aa63a90f51d5; reported no Lua CLI flag. Two fresh copies, no input save, paused title/New game selected, loaded Lua in Qt scripting UI then resumed. Both completed 611 frames, 13 valid PNGs, no report errors; all 13 screenshot byte hashes reportedly match. Prior comparator returned INCOMPARABLE exit 2 solely due to first absolute frames 4363 and 6939. Evidence archive owner-reported SHA-256 0176389c9a960e03089705b82e06bfac9913e39e125a15910f57f1987b15ae68; archive attachment was not visible to orchestrator at handoff. No independent raw archive verification claimed.
PT1.2A offline tests and runtime discovery accepted on owner report. PT1.1 native execution demonstrated on owner report; visual repeatability verdict pending updated comparator and evidence review. Headless runner not yet reproduced.

## Change
Existing replay.lua anchors its frame counter at the first observed callback; report() validates consecutive absolute counters, relative frames, masks and labels per run. Compare complete traces by replay-relative frame, not absolute emulator lifetime. Keep both absolute origins and signed B-minus-A offset as provenance. Require matching initial PNG byte hash as a visible starting-state gate; all existing identity/environment/fresh-save and per-run evidence checks retained. Initial checkpoint difference -> INCOMPARABLE; later boundary difference -> DIVERGED; invalid/missing evidence -> INVALID_EVIDENCE. MATCHED_BOUNDARIES proves relative input and sampled visual boundary repeatability only, not whole-state determinism or gameplay acceptance. Optional --strict-frame-origin retains absolute origin equality for clock-sensitive diagnostics; equal absolute frames alone do not prove equivalent hidden state. No replay engine or ROM changes. Six new offline regression tests exercise differing origins, later divergence, initial mismatch, strict mode, gap and wrong input. No change to PNG encoding policy.

## Local acceptance (reuse existing runs, no native rerun necessary)
From the isolated playtesting clone, preserve any local edits and generated evidence. Fast-forward only:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 16 passing tests. The six added tests have not been executed by the orchestrator.

Set A and B to the two existing original run directories (must retain their disposable ROM copies; no input save). Do not overwrite original manifests, CSV, screenshots or old comparison. Use new output filenames:
```sh
A="/path/to/original/run-a"
B="/path/to/original/run-b"
python3 tools/playtest/compare_runs.py "$A" "$B" > pt1-1b-comparison.json
echo "relative exit=$?"
cat pt1-1b-comparison.json
python3 tools/playtest/compare_runs.py "$A" "$B" --strict-frame-origin > pt1-1b-strict.json
echo "strict exit=$?"
cat pt1-1b-strict.json
```
Expected based on owner report: relative exit 0, MATCHED_BOUNDARIES, frames 611, checkpoints 13, initial_checkpoint_matches true, first_emulator_frames {a:4363,b:6939,b_minus_a:2576}, changed_checkpoints empty; strict exit 2 with only first_emulator_frame difference. These are expected results, not executed results. Comparator regenerates report.json in each original run; preserve old reports in archive if needed. If original directories no longer exist, do not modify evidence to make it pass; report missing originals, and repeat only if needed.

## Return packet and next action
Return HEAD, 16-test output/exit, both new comparison JSON files/exit codes. Attach original PT1_1A-native-evidence.zip directly to chat (not just its local path); do not include ROM/save/BIOS/executables. If raw archive review and re-evaluation agree, accept PT1.1 for visual boundary repeatability and proceed to PT1.2B reproducible headless adapter and native failure/cleanup cases. Keep clock-sensitive state validation deferred to PT2. No main merge, no gameplay change, no mandatory CI.
