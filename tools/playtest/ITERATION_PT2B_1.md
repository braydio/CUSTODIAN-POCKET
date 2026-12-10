# PT2B.1 — Common diagnostic observation contract

## Parent
PT2A.4 accepted; see evidence/PT2A4_ACCEPTANCE.json. Independent verification of the exact 69-entry patrol packet, all 36 PNGs, 2730 input rows, 2733 scalar rows, 1822 patrol rows and sampled contact measurements. A/B alert 706, windups 787/844/903, HP drops 803/863 (absolute 1462/1522), final HP 80; no raid or unique hit attribution. Transcript 80 tests in 7.238s (owner reported 7.230s). PT2A closed at its tested scope. No claim of full actor/map enumeration, active raids, research, batteries, whole-state determinism, fairness, balance, audio/FPS or persistence.

## Contract v1
PT2B.1 is an OFFLINE, privileged diagnostic projection of four immutable, previously accepted RC35E archives. No gameplay, emulator, native launcher, memory access or scenario changes. observation_contract.py accepts only a fixed case and approved exact archive hash, reads selected A run without extraction, checks manifest ROM/ELF/schema/runner/sampling identity, complete scalar report, input alignment, optional tile/patrol stream alignment and sampled scalar events against adjacent rows. Prior independent acceptance provides evidence integrity and semantic gates; this is not a general untrusted packet validator or fresh gameplay acceptance. An output contains:
- contract_version=1, access=privileged_diagnostic_only, policy_eligible=false, lineage (archive/run prefix, ROM/ELF/engine/schema and stream digests).
- Per-frame observations with relative_frame, emulator_frame, checkpoint, current scheduled input (null at initial sample), consistency=raw_frame_end_not_atomic, six groups (game, operator, inventory, infrastructure, structures, hostiles). Missing capability explicitly availability=not_sampled, values=null; actual zero and raw -1 remain values. No carry-forward, hidden identity inference, interpolation, or future-derived data in frame observations. Five fixed cell coordinates and one scenario-specific slot only; these are not complete world/entity collections.
- sampled_events preserves the original selected scalar transitions, checked against adjacent observations; tagged raw_not_causal. Cache resets are retained as raw transitions, not structure destruction. No new general tile/actor event detector yet.
- retrospective_facts are separate offline lane-specific checks: construction cache at first greater tick after recorded debit in the accepted economy prefix, verified storage increase in accepted 900-frame neutral window, and observed HP decrease in accepted passive patrol window. The recorded debit frames are specific to these accepted fixtures, not a live detector. No generic coherence or causal assertion. No retrospective facts embedded into earlier frame records.

Preflight: seven new tests passed in 0.001s; exact local module/test Git blobs verified against branch. All four archive exports executed twice in actual CLI, byte-identical outputs; see evidence/PT2B1_PREFLIGHT.json. During commit verification a copied ROM hash omission was corrected against the independently accepted infrastructure schema before delivery; final module blob matches executed source. Full 87-test suite remains owner gate. The four cases total 6691 observations, 106 sampled events and nine retrospective facts. No normalized outputs committed.

## Local execution (offline only)
From isolated playtesting checkout:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expected 87 tests (80 prior + seven contract tests). Stop on error. No native runtime rebuild or replay. Use actual local paths of existing accepted archives (if relocated, set ROOT appropriately). Output directory created with mktemp; exclusive creation refuses overwriting.
```sh
ROOT="$HOME/Downloads"
OUT="$(mktemp -d)"
python3 tools/playtest/observation_contract.py movement "$ROOT/PT2A1-dense-telemetry-evidence.zip" --output "$OUT/movement.json"
python3 tools/playtest/observation_contract.py economy "$ROOT/PT2A2-paced-economy-evidence.zip" --output "$OUT/economy.json"
python3 tools/playtest/observation_contract.py transfer "$ROOT/PT2A3-first-conveyor-transfer-evidence.zip" --output "$OUT/transfer.json"
python3 tools/playtest/observation_contract.py patrol "$ROOT/PT2A4-patrol-contact-evidence.zip" --output "$OUT/patrol.json"
(cd "$OUT" && sha256sum movement.json economy.json transfer.json patrol.json)
```
All four CLI calls must exit 0 and report DIAGNOSTIC_CONTRACT_VALID. Expected output SHA256:
```text
7640407e9000fe580aed0e0ae2af92fa374985c815eaebf94d0370f1731decda  movement.json
df4d2d5ebc3926816fc62199584c447e5f50ec3ebb473dbd34bf42a0822de85c  economy.json
497407f449da336afe2d26067119616b1b578de8da71025ea497833d43a86805  transfer.json
68279ddb92cbd0cb66ea53e225864bced77711f87eeb9cbffe9afe205fc336d2  patrol.json
```
Expected observations/events/facts: movement 612/16/0; economy 1741/30/3; transfer 3427/48/4; patrol 911/12/2. Inspect distinct absent groups, raw cache zeros vs separate first-later-tick facts and storage/patrol facts:
```sh
python3 - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
for case in ("movement","economy","transfer","patrol"):
    r=json.loads((p/(case+".json")).read_text())
    assert r["policy_eligible"] is False
    assert all(x["consistency"]=="raw_frame_end_not_atomic" for x in r["observations"])
    print(case, {k:v["availability"] for k,v in r["observations"][0]["groups"].items()})
    print(r["retrospective_facts"])
r=json.loads((p/"economy.json").read_text())
assert r["observations"][594]["groups"]["infrastructure"]["values"]["active_count"]==0
assert r["observations"][617]["groups"]["infrastructure"]["values"]["active_count"]==1
assert r["retrospective_facts"][0]["relative_frame"]==617
PY
```
Return HEAD, 87-test result, four CLI summaries and output hashes, and semantic inspection output. No new ZIP or native runs needed. If any archive is absent or hash differs, stop and report exact blocker; do not substitute or mutate inputs.

## Next
PT2B.2 will generalize observation/event semantics for validated run ingestion beyond pinned archives, including explicit capability negotiation, unknown/in-flight handling and run-scoped structure/actor observations. PT2C introduces separate fair player perception and adversarial information-leak tests before live policy. Active raids and battery/research behavior remain untested objectives, not inferred from raw sentinel values. No gameplay/main edits or mandatory CI.
