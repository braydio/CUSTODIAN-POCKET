# PT2B.2 — Reusable dense-run ingestion and capability contracts

## Parent
PT2B.1 accepted: [acceptance record](evidence/PT2B1_ACCEPTANCE.json). Owner confirms 87/87 tests, all four independently generated export fingerprints, explicit not-sampled capabilities and raw/retrospective separation. Local text log was reported, not attached; no additional native run or ZIP required. Existing archive normalizer, golden hashes, earlier evidence and gameplay are unchanged.

## Implementation
New ingest_run.py accepts a **completed trusted-local run directory**, not an archive SHA allowlist. It supports legal normalized dense core/infrastructure schedules (up to 200 unique steps, 4096 total replay frames) from the exact accepted RC35E ROM, validation/ELF/schema/engine identities and Protocol 2 runner. Fixed tile and patrol extensions are mutually exclusive, require the infrastructure profile, and remain tied to their already validated schedules. Other ROMs, engines, runner identities, checkpoints-only, saved/partial/error runs or mismatched profiles refuse. General ingestion here means arbitrary legal dense scalar schedules and the two existing extensions within this version-bound capability envelope, not all game releases, arbitrary actors or a full-world schema.

Checks bounded fixed artifact filenames (regular files; no symlink artifacts), manifest, boot trigger and frame origin, fresh no-save environment, process completion/reaping/cleanup, exact protocol sequence and heartbeat count, result marker, report parity, checkpoint PNG framing/size/hash, all controller frames/masks, recomputed scalar report with schema bounds, complete recomputed scalar events/action summaries, and optional aligned extension CSVs plus recomputed tile/patrol verdict. Undeclared extension files or mismatched verdicts refuse. Output includes contract v1 observations, ingestion version 1, explicit capabilities, content-derived packet run_id and artifact/PNG lineage digests, checked action summaries, sampled scalar events and new extension events. Each extension event is a sampled raw field change with relative/absolute frame and action-window label, not an outcome or causal attribution. Structure observations describe five fixed cells; hostile slot 0 is not a durable entity ID. Missing capabilities remain null/not_sampled; no carry-forward. All frames raw_frame_end_not_atomic, cache may_be_in_flight; no retrospective fact promotion in this general ingester. The separate archive-specific retrospective verifier remains authoritative at its earlier tested scope. No fair policy access; policy_eligible=false.

The ingester is read-only over trusted local run artifacts; only writes a new explicit output using exclusive creation. It does not rehash absent ROM/executable bytes, execute Lua, authenticate a fabricated coherent packet, fully decode PNGs, handle concurrent file mutation, or sandbox arbitrary untrusted directories. RUN_EVIDENCE_CONSISTENT means internal consistency under the approved evidence contract, not gameplay success. No gameplay/main, emulator, launcher or scenario modifications. No new native run required.

## Preflight
See [verified result](evidence/PT2B2_PREFLIGHT.json). Exact Git-blob-matched new modules and existing validators with minimal pt1 HERE/sha shim: seven unit tests passed (0.004s). Ran integration helper on all four accepted archive fixtures and additional transfer scalar-only control C. Twice invoked actual CLI per lane, exact normalized observations/scalar events match PT2B.1, deterministic bytes, 6691 observations/106 scalar events/826 raw extension events (626 tile, 200 patrol)/163 action summaries across the four selected A lanes. Nine deliberately corrupted scratch artifacts refused (engine, input, incomplete scalar, event report, cleanup, PNG, undeclared extra, missing tile, false extension verdict); existing output refused unchanged. Original ZIPs unmodified. Full 94-test suite not run by orchestrator. No live/native claim from offline tests.

## Owner gate (offline)
From isolated playtesting checkout:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
```
Expect **94/94 tests** (87 prior + seven new). Stop on failure. Run the integration helper with normal Python (not optimized -O, as it uses assertions). Set ROOT to the directory containing the four exact accepted archives if not Downloads:
```sh
ROOT="$HOME/Downloads"
python3 tools/playtest/verify_ingestion.py "$ROOT"
echo "ingestion gate exit=$?"
```
It stages allowlisted copies in a fresh temporary directory, uses the exact prior archive hashes via the unchanged PT2B.1 normalizer, checks projections and distinct capability/run lineage, executes CLI twice per lane, tests corruption refusals on scratch copies, removes only its temporary directory. No native builds/runs, downloads or binary inputs. If archive missing/hash differs, preserve blocker; do not substitute. Expected INGESTION_FIXTURES_VALID, exit 0, golden_projection_match=true, corruption_refusals=9, exclusive_output_refusal=true, additional_control=transfer-control-C. Expected output rows (counts are observations/scalar events/extension events/action summaries):
```text
movement  612/16/0/12     4398c67f7544beae0d56e733b107d0060f128301fc39d72fd4dc340e4494d8af
economy  1741/30/0/55     fa7d33239d162fcfa5f16b635497bda81cd45e56b27e1700134b27c68821c033
transfer 3427/48/626/85   2a030ed7b5dbb0d57842bc0fbe9a92c536418c032a9ad818f3be87258c098887
patrol    911/12/200/11   e9dfc1928861bdd149fd045c1fe340b0805f577f390b96111fa6b047eb27ad32
```
Exact golden SHA256 and run_id expectations also in preflight JSON. Compare these to the integration output. Optional usage on an existing completed compatible run directory (not a required additional gate):
```sh
python3 tools/playtest/ingest_run.py /actual/pt1-run-directory --output /new/path/diagnostic-contract.json
```
The new path must not exist; all required artifacts (including checkpoint PNGs) must be present. Keep generated output private/local; do not commit run artifacts.

Return HEAD, clean status, 94-test result, fixture verifier full JSON and exit, exact output hash comparisons. No new ZIP or native replay required. Stop at first failure. Following acceptance, PT2C.1 introduces a separate minimal **player-visible** perception interface with screen-grounded features and explicit unknowns, no privileged telemetry exposure, adversarial leakage tests and offline policy-input verification. Active raids, battery/research behavior, general actor/map discovery and live control remain distinct subsequent objectives. No mandatory CI/main changes.
