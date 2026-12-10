# PT2C.1 — Screen-only perception contract

## Parent
PT2B.2 accepted: [record](evidence/PT2B2_ACCEPTANCE.json). Owner reproduced 94/94 tests and all exact golden counts, hashes and run IDs; nine inconsistent evidence cases and exclusive-output checks passed. Reported local transcript was not attached. No native rerun.

## Scope and implementation
player_perception.py is a standalone single-image feature extractor. perceive(png: bytes) accepts one bounded native 240x160 PNG (up to 1 MiB), decodes RGB pixels using Pillow, and returns only perception version, screen context, visible health/stamina meter fill widths, and explicitly unknown features. No diagnostic module, memory reading, run metadata, filename, timestamp, action schedule or future frame enters the extractor. It recognizes the two sampled RC35E header templates and the HUD heart/STA glyphs. Meters require uniform rows and contiguous fill/empty pixels. Unknown screens and occluded/malformed meters return unknown/null, not zero. Visible zero is distinct. The HUD label does not certify game mode; exact health/stamina, inventory, world position, menu selection, power, enemy position and other unrecognized fields remain unknown. Header templates and glyph shapes are derived from rendered UI; no whole-image lookup or use of internal state. Fixed RGB signatures may not recognize different palettes, scaling, versions or menus; warning colors tested synthetically only. No generalized OCR, map discovery, action recommendation, live policy integration or sandbox claim. This is a first narrow fair-input boundary, not proof that a future policy process is isolated.

The separate verify_perception.py fixture harness pins the four accepted archive hashes, reads only image members into the extractor, and compares C/A/B outputs. Member names are used for evaluation outside the extractor, never supplied to the perception function. Altered PNG text metadata is tested without changing decoded pixels. Existing diagnostic code, schemas, native adapter and scenarios remain unchanged.

## Preflight
[Record](evidence/PT2C1_PREFLIGHT.json) pins three exact Git blobs. Eight new unit tests executed successfully (0.026s); 501 actual archived native PNGs processed, 167 metadata-altered copies invariant; all matched C/A/B projections identical. Native screenshot measurements: full health 42/42 pixels, heavy-attack stamina 25/36 pixels, final patrol health 33/42 pixels. These are visible bar lengths, not exact stats. Full 102-test suite pending. Pillow 12.3.0 used locally; dependency required for new tests, no install attempted.

## Owner gate — offline only
From isolated playtesting checkout:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -c 'import PIL; print(PIL.__version__)'
python3 -m unittest discover -s tools/playtest -v
```
Expected 102 tests (94 prior + eight new). If Pillow unavailable, report dependency blocker; no automatic global install. Use an existing suitable Python environment if available, consistently for tests and helper. No native rebuild or game replay required.

```sh
ROOT="$HOME/Downloads"
python3 tools/playtest/verify_perception.py "$ROOT"
echo "perception gate exit=$?"
```
Set ROOT to actual location of the four exact accepted evidence archives. Expected SCREEN_PERCEPTION_FIXTURES_VALID, exit 0, images_processed=501, matched_lane_projections=true, metadata_isolation_cases=167. No originals changed. Expected per-lane checkpoint counts (title/confirmation/HUD/unknown):
```text
movement 13  2/3/8/0
economy  56  2/3/44/7
transfer 86  2/3/64/17
patrol   12  2/3/7/0
```
Expected projection hashes:
```text
84aa58142559f7915951f67de632f1d8e0b76c735f6b3a82d6ad0bb1af182d49  movement
c8328a95797114bc1a75ba06a25831b7ecac42519c740499545dd81b6161e7d6  economy
0ac802006e107f37eab8cc63b6839a7f6f55c45f5c42afdf5d659860b444b027  transfer
b99460f2a6cda672962b6b6b32754adc71ee18e5d3cedbd0ebb55041ddfb5947  patrol
```
Missing unknown counter in a case means zero occurrences. Unrecognized construction/catalogue screens are intentional unknowns, not failed recognitions of supported HUD. If test/helper fails, stop and preserve output, no changes to inputs. Optional standalone inspection: python3 tools/playtest/player_perception.py /actual/native-checkpoint.png.

Return HEAD, clean status, Pillow version, full suite result, complete fixture JSON/exit and exact output hash comparisons. No new ZIP or native run required. Next PT2C.2 expands screen-grounded menu recognition, then tests a separate policy consumer with only current visible features and bounded action history. Live policy isolation and interactive runtime integration remain distinct subsequent gates. No main/gameplay changes or mandatory CI.
