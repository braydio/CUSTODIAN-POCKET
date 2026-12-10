# PT1.1A — recovered historical control; PT1.2A runtime probe

## Acceptance record (owner report, 2026-12-09)
- PT1.1 tested commit 00527d0425841b88e914c850760f0d8cd208f6e1. Owner used a new isolated clone, preserved the prior dirty worktree, and reported six offline tests passing, exit 0, 0.024 seconds.
- Installed /usr/bin/mgba, reported 0.10.5. No native sessions were attempted because the exact RC34C.3 ROM was missing locally. RC28 was correctly not substituted. No native manifests, reports, or comparison exist from this iteration.
- Orchestrator recovered the original 16,777,216-byte RC34C.3 ROM from the owner's prior ChatGPT artifact library, verified SHA-256 0804537776459eaf1e440e4c6bb31e01bd9d8cab6fcae877a03f47232de25085, header checksum and revision 38, and provided the verified original as a chat download. No reconstruction, game edits, binary publication to GitHub or main changes. Local receipt/hash still to be verified by owner.
- PT1.1: PARTIAL; offline gate passed; native repeatability pending. PT1.2A: candidate implementation of runtime capability probe and synthetic process checks; not yet executed locally. PT1.2B full native headless runner/provenance/cleanup remains open.

## Owner next actions
Use the new isolated clone from your last report. If clean, fast-forward only:
```sh
git status --short
git fetch origin playtesting
git merge --ff-only origin/playtesting
git rev-parse HEAD
python3 -m unittest discover -s tools/playtest -v
python3 tools/playtest/probe_runtime.py /usr/bin/mgba mgba-qt > pt1-runtime-probe.json
cat pt1-runtime-probe.json
```
Expected: 10 offline tests (six accepted PT1.1 tests + four synthetic process tests). Probe starts no ROM and uses only --version and --help with fresh temp HOME/XDG dirs, no shell, an 8-second per-command limit and 64 KiB captured-output limit. A timeout, nonzero exit or absent executable is a diagnostic outcome; probe exit 0 means report generated, not emulator readiness. It is not a security sandbox and does not validate arbitrary descendants or native replay cleanup. Review output for sensitive local paths before sharing. Exact mGBA 0.10.5 upstream shared CLI uses -s for frameskip, not Lua loading. Do not guess --script or headless flags. Reference https://github.com/mgba-emu/mgba/blob/0.10.5/src/feature/commandline.c.

Download recovered ROM from current chat, then:
```sh
ROM="/absolute/path/to/CUSTODIAN-GBA-v1.0.0-rc34c3.gba"
sha256sum "$ROM"
for trial in A B; do
  python3 tools/playtest/pt1.py prepare --rom "$ROM" --validation tools/playtest/baselines/rc34c3.validation.json --scenario tools/playtest/scenarios/rc34c3-gameplay-smoke.json
done
```
Stop on hash mismatch; use exact hash above. No --save. Follow ITERATION_PT1_1.md for environment metadata, reports and comparison. If you have a known headless Lua runner, use its verified command and preserve provenance. Otherwise, if a scripting-capable Qt frontend is available, use the documented paused script-loading method twice with identical initial conditions, in separate disposable sessions/configurations. A frontend name or successful --help is not proof of Lua support. If neither runtime path exists, stop after preparation/probe and return that evidence; the next slice will implement/provision a pinned headless adapter. No installation or new global config required by this iteration. Keep 60s no-progress and 180s total limits per run; close disposable session after completion/error.

## Return packet
HEAD, ten-test output and exit, probe JSON, local ROM hash, whether native execution path is available. If native runs succeed: both full PT1.1 evidence packets and comparison/exit, actual runner command/build and settings. If blocked: exact blocker and any generated manifest(s), no invented native results. Never include ROM, saves, BIOS, binaries or personal paths in committed evidence. Do not commit generated probe/run outputs by default.

Next: native repeatability disposition, then PT1.2B reproducible headless runner and failure handling. Independent runtime engineering may proceed before PT1.1 acceptance; native-dependent milestones remain gated.
