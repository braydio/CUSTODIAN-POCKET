# CUSTODIAN Playtest Lab — PT1

**[Canonical testing roadmap](ROADMAP.md) · [Current iteration PT3A.8 — adaptive extractor-to-industry integration](ITERATION_PT3A_8.md) · [PT3A.7 bounded adaptive extractor settling](ITERATION_PT3A_7.md) · [PT3A.6 adaptive solar-to-industry integration](ITERATION_PT3A_6.md) · [PT3A.5 adaptive solar settling](ITERATION_PT3A_5.md) · [PT3A.4 integrated production objective](ITERATION_PT3A_4.md) · [PT3A.3 powered extractor bootstrap](ITERATION_PT3A_3.md) · [PT3A.2 earlier solar bootstrap](ITERATION_PT3A_2.md) · [PT3A.1 continuous industrial objective](ITERATION_PT3A_1.md) · [PT2C.5 persistent Storage placement](ITERATION_PT2C_5.md) · [PT2C.4 persistent native selection](ITERATION_PT2C_4.md) · [PT2C.3 native screen-driven selection](ITERATION_PT2C_3.md) · [PT2C.2 menu perception and selection](ITERATION_PT2C_2.md) · [PT2C.1 screen-only perception](ITERATION_PT2C_1.md) · [PT2B.2 reusable dense-run ingestion](ITERATION_PT2B_2.md) · [PT2B.1 common diagnostic contract](ITERATION_PT2B_1.md) · [PT2A.4 active patrol contact](ITERATION_PT2A_4.md) · [PT2A.3 first conveyor transfer](ITERATION_PT2A_3.md) · [PT2A.2 accepted native economy](ITERATION_PT2A_2.md) · [PT2A.1 dense observations and events](ITERATION_PT2A_1.md) · [PT1.3 RC35E intake and telemetry pilot](ITERATION_PT1_3.md) · [PT1.2B.2B flash/watchdog](ITERATION_PT1_2B2B.md) · [PT1.2B.2A supervised runtime](ITERATION_PT1_2B2A.md) · [PT1.2B.1 headless bring-up](ITERATION_PT1_2B1.md) · [PT1.1B relative-frame repeatability](ITERATION_PT1_1B.md) · [PT1.1A runtime probe](ITERATION_PT1_1A.md) · [Original PT1.1 repeatability instructions](ITERATION_PT1_1.md)**


Canonical testing workstream: branch `playtesting` of braydio/CUSTODIAN-POCKET. PT1 is an independent development tool, not a gameplay change. No main merge, game source edit, shared CI requirement, deployment or release designation is implied. Gameplay and art development proceed independently. Use a separate Git worktree or clone. Future merges/rebases are reviewable; do not overwrite the gameplay branch. Prefer the repository's dispatcher if one exists; no root AGENTS.md or playtesting branch was found at bootstrap.

## Requirements
Python 3.9+ (standard library only); mGBA Qt 0.10+ with Lua scripting enabled. API: https://mgba.io/docs/scripting.html. PT1 uses the documented frame and key-read callbacks, setKeys/getKeys, currentFrame, ROM checksum and screenshot. A headless mGBA 0.10.5 run on RC34C.3 is documented below. Verify exact emulator version and configuration in evidence notes. No external MCP or networking required.

## Quick start
From a checkout of the repository's main branch:
```sh
git fetch origin
git worktree add ../CUSTODIAN-playtest -b playtesting-local origin/playtesting
cd ../CUSTODIAN-playtest
python tools/playtest/pt1.py prepare --rom /path/to/CUSTODIAN-GBA-v1.0.0-rc33e.gba --validation releases/rc33e/validation.json
```
Use the ROM from the matching release download; the repository backup is delta-based, not a standalone ROM store. For a subsequent release, supply its matching validation JSON and ROM explicitly. Do not assume branch HEAD identifies the tested binary.

1. Preparation prints a new unique run directory. It checks SHA-256, size and GBA header checksum, copies the ROM, and writes manifest.json and run.lua. If you need an existing save, add --save /path/to/backup.sav; this copies the file and records its hash. Never load the live playthrough's ROM/save in this test session.
2. Open a separate mGBA Qt session/profile with a disposable save directory (or verify saves go alongside the unique ROM basename). Disable automatic savestate loading, cheats, rewind, physical controller input and any conflicting Lua scripts. Open ONLY the unique .gba in the printed run directory; pause before loading the generated run.lua via Tools > Scripting > File > Load Script. For a fresh smoke test, start from the title screen; save-based tests require an explicit starting screen and scenario. Note emulator version/profile, initial screen, BIOS settings and any timing configuration.
3. Resume. The script injects scheduled GBA button masks, records completed frames and captures the initial screen and each action boundary. Do not touch controls or reset. The console reports REPLAY_COMPLETE or ERROR; on normal completion it releases keys and removes its callbacks, but does not automatically close the emulator. Pause/close the disposable session afterwards. If scripting is aborted externally, close the session and use a new run directory.
4. Run `python tools/playtest/pt1.py report /path/to/printed/run`. This validates ROM identity on disk, expected frame count, consecutive emulator frame numbers, input masks and screenshot headers/dimensions. It writes report.json and exits nonzero on incomplete/failed evidence. Inspect the actual images: title, movement, sprint and punch. The default schedule is an input smoke test, not an assertion that title menus, movement or combat succeeded. No pass is claimed merely from valid evidence.
5. Preserve manifest.json, inputs.csv, result.txt, report.json and PNGs with local notes. Keep run directories untracked; share a redacted evidence bundle when needed. Do not publish personal saves. Save data and ROM copies are not needed for the report handoff if they are kept locally; hashes identify them.

Optional custom scenario: pass --scenario path.json. Format:
```json
[
  {"label":"idle","frames":120,"keys":[]},
  {"label":"walk","frames":20,"keys":["RIGHT"]},
  {"label":"stop","frames":10,"keys":[]},
  {"label":"strike","frames":2,"keys":["B"]}
]
```
Allowed keys A B SELECT START RIGHT LEFT UP DOWN R L. Frames are emulator frames (~60 Hz on GBA), not CUSTODIAN simulation ticks. Maximum 200 steps and 36,000 frames per run. Labels must be unique. Start state matters; replay is not deterministic across differing saves, emulator settings or boot timing.

Offline test command: `python -m unittest discover -s tools/playtest -v`. These are harness tests using synthetic data, not evidence of actual ROM execution.

## Acceptance and future work
The RC34C.3 [evidence bundle](evidence/CUSTODIAN-PT1-RC34C3.zip) includes a 611-frame headless mGBA 0.10.5 replay, screenshots, and the before/after evidence. Use `--scenario tools/playtest/scenarios/rc34c3-gameplay-smoke.json` with the matching ROM and validation manifest. The Qt workflow has not been tested. Record the real smoke result separately; a failure is a harness/compatibility finding until gameplay is isolated. Audio, native FPS, cold saves, campaign balance and RC33E raid agency are not certified by PT1. PT2 adds version-matched ELF-symbol/telemetry reads; PT3 adds natural campaign scenarios (including four solar arrays, extractor, metal/electronics fabricators, stores and battery), ignored vs intervention raid replays and repeatability. PT4 autonomous Operator, PT5 batch balance, PT6 optional CI evidence. No global required status check or feature-development dependency until expressly approved.
