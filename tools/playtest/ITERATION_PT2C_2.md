# PT2C.2 — Construction menu perception and bounded selection policy

## Parent
PT2C.1 accepted: [record](evidence/PT2C1_ACCEPTANCE.json). Owner reports 102/102 tests and matching all four golden projections, 501 images and 167 metadata checks with Pillow 13.0.0 (orchestrator 12.3.0); no environment changes. Existing screen perception, diagnostic modules and golden fixtures remain unchanged.

## Scope
The new menu_perception.py recognizes bounded visible RGB regions: Build catalogue header, Factory category, Extractor/Storage highlight, Ready/Need materials status, and HUD placement tool labels with recognized Invalid site/A Place prompts. Fixed cropped region signatures are calibrated from actual accepted RC35E screenshots (not whole-screen hashes, filenames or action labels). Other categories and tool types remain unknown. Placement prompt is not proof that placement would succeed.

storage_policy.py consumes only the current menu-view dictionary and a bounded tuple of actually issued commands supplied by the caller. Objective: select Storage from the Factory catalogue; stop at visible Storage placement-tool confirmation. Recommend RIGHT once when Extractor highlighted, then A once only when Storage highlighted and Ready. Each command is a recommendation for 18 held frames plus 30 released frames, based on accepted paced controls. If expected visual change does not arrive, WAIT rather than repeat. If Storage tool is already visible, SELECTED with no input. Unknown or unaffordable states WAIT. No automatic placement, no controller execution, no inference of hidden game state. No generic navigation, live policy, or process sandbox. Assumes fresh genuine visual observations and truthful action history. Recommendation tests are counterfactual evaluations of saved screenshots, not proof that a new policy drove the original replay.

## Preflight
[Record](evidence/PT2C2_PREFLIGHT.json) pins four exact locally tested Git blobs and two unchanged dependencies. Six isolated tests passed (0.013s). Fixture helper executed twice against exact accepted archives with byte-identical output: 501 images, 167 metadata invariance checks, identical matched C/A/B views. On both accepted economy and transfer sequences, RIGHT/WAIT/A/WAIT/SELECTED checks passed. Later unaffordable Storage correctly WAITs. Four selected checkpoints from preserved unpaced failure produce WAIT (first three show Extractor, final unsupported); no false confirmation. No full 108-test suite or native execution claimed.

## Local gate (offline only)
From isolated playtesting checkout:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -c 'import PIL; print(PIL.__version__)'
python3 -m unittest discover -s tools/playtest -v
```
Expected 108/108 tests (102 prior + six new). Keep existing Python/Pillow environment; stop on first failure.

```sh
ROOT="$HOME/Downloads"
python3 tools/playtest/verify_menu_policy.py "$ROOT"
echo "menu policy gate exit=$?"
```
ROOT must contain the four accepted archives used for PT2C.1 plus the original PT2A2-first-native-failure.zip (SHA256 385449949596cb78870a4fe0e3ec99ae079641664666155cc32667875e0fc498). No substitutions or new runs. If archive unavailable, report the exact blocker.

Expected MENU_POLICY_FIXTURES_VALID, exit 0, images_processed=501 (accepted lanes only), metadata_isolation_cases=167, matched_lane_projections=true, successful_selection_lanes=["economy","transfer"], unaffordable_refusal=true. Four negative_checkpoints all WAIT with no action. Expected menu contexts (catalogue/placement_tool/unknown):
```text
movement  0/0/13
economy   7/18/31
transfer  17/18/51
patrol    0/0/12
```
These are menu-only features; unknown here does not supersede PT2C.1 HUD recognition. Projection SHA256:
```text
df6f052f136ea1db13e1a7d6925a9a01497e83aaf155ebed004787aa6b75aaef  movement
0289c2dcf15ed6ea9ee1a7c3d5450eaa8b4335754fa73de55b290720cd5e71a2  economy
98f40c3a5ef1d807abf8801f16ace4b320f44f95857d83a4621333a7627ed756  transfer
a196d049c373596834f412306474f4aef3ad543a55f68ec6177ca84e3f0ff826  patrol
```
Complete output JSON preflight SHA256 06064a34d002f44933a781cadebe880c88105b8bfc99f1bfc60925b03de4882d (if saving stdout exactly as emitted). Return HEAD, clean status, Pillow version, test result and complete verifier output/exit. No new evidence ZIP or native replay needed.

## Next
PT2C.3: bounded interactive runner/policy boundary, with neutral waits, fresh screen captures, action history, overall decision/time budget and observable confirmation. Demonstrate a small native menu-selection objective, with separate privileged outcome evaluation and no automatic placement until verified. Existing fixed recognizers do not establish general policy isolation or held-out screen robustness. Active raids, research/battery behavior, general actors and full campaign autonomy remain separate objectives. No gameplay/main changes or mandatory CI.
