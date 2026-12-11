# RC36C — Relic Warden Progression (CE5) — implementation handoff

## Decision and exact baseline
RC36B is approved for candidate development, not full native gameplay acceptance. Owner evidence commit 1da1e368423e50733f4223ebe8acb71874e3424c establishes native mGBA-Qt 0.10.5 Continue, v42-to-v43 save, CRC/commit-valid alternate banks, complete emulator shutdown and cold Continue. The disposable profile used portable.ini plus [override.CUDO] savetype=FLASH1M and diagnostic ID 0x1362. Automatic device detection is not fixed or verified. Native v41 migration, native civic/quest detail and ruin recovery/rewards, audio/timing, real campaign continuity and full historical regressions remain open. The owner's real save and backups remain out of scope for destructive testing or publication.

- Repository: braydio/CUSTODIAN-POCKET, main; evidence parent 1da1e368423e50733f4223ebe8acb71874e3424c.
- Immutable published parent: https://github.com/braydio/CUSTODIAN-POCKET/releases/tag/v1.0.0-rc36b, tag commit 835b1ae05cc7bdb2a8b54d7ab744c08389608ef8.
- ROM: CUSTODIAN-GBA-v1.0.0-rc36b.gba, 16777216 bytes, SHA256 8379c59d3b621cff8b823c0a5a9d25e4a1f0ad01a410485c15c0d3484c840a01.
- Source ZIP: CUSTODIAN-GBA-v1.0.0-rc36b-source.zip, 45792862 bytes, 1439 entries, SHA256 17ea07d4f5bc79cdb3665365701f30d255ad93f98b317505df0addaaa2f21014.
- Save schema v43, game code CUDO, FLASH1M, two 64 KiB redundant banks in a 128 KiB battery save. Native fixture hash before 79d53428c16834a8667ea6b35f896dfb25bc646e83af21fc2c82385aae396c65; committed post-save/cold-reload SHA256 c269db450ddfcf8aeefc4f53f7d948816fcc023a087b0ed130c881ce364842d6 (metadata only; migrated save bytes not supplied). Bank 0 v42 generation 1 payload 7728; bank 1 v43 generation 2 payload 7761; both valid.
- Parent EWRAM 250676/262144, IWRAM code 21656 + BSS 2344/24576 safe limit; headroom 11468/576 respectively. No actor pool or world array expansion without measured budget.

## Existing implementation: extend rather than duplicate
The exact RC36B archive already contains RC21's anchored Warden in territory.h, with draw_warden in game.c, warden_art.h/py, RELIC_WARDENS_RC21.md and test_rc21.py. A single campaign guardian forms at a qualifying occupied Dominion relay, redirects damage from the relay, has 32 HP, two health bands and locked radial-pulse windup/recovery, and grants an existing once-only warden_reward repair benefit. persistence.h already serializes six logical Warden fields from v17 onward. RC36B also has independent Archive Annex repair tech and 24 quests. Do not overwrite or re-award either benefit. Audit actual combat, military, hold_damage, warden_sane, serialization and legacy migration before changes. Original CE5 requirements: docs/roadmaps/original/COMBAT_EXPANSION_ROADMAP.md.

## First playable slice
1. Make the existing guardian a genuine expedition objective: discoverable location, readable guarded relay status, deliberate entry and safe disengagement/re-entry. Preserve existing sites, relay and economy behavior and normal route reachability. No forced progression gate.
2. Introduce a distinct second-phase attack pattern beyond merely increasing pulse radius/damage, with locked direction/area and readable native-scale telegraph, sufficient reaction time, cover/elevation/dodge counterplay and exploitable recovery. Integrate existing B, L+B, dodge and military damage; avoid damage through walls, repeated hit ticks and stale locks. Keep bounded anchored encounter; no second actor pool.
3. Defeat must unblock a meaningful guarded objective and award an earned exclusive technology benefit with actual gameplay effect. Preserve existing repair reward; if adding a relic-core reward or distinct unlock, track it independently and exactly once, including saves made before/after defeat, exhausted inventory, prior Warden winners and new campaigns. Never make an older completed Warden campaign lose or repeat its reward. Choose and document how legacy completion is recognized; avoid a permanent softlock if relay is removed, Operator dies, leaves, or loads mid-attack. No duplicate reward on replay/recovery.
4. Add readable HP/phase/guard status and provisional distinct phase visuals; register real native art/animation contracts in ARTWORK_DEPENDENCIES.md. No production art approval claim. Optional Quest Book Chapter VII goals only if supported by real actions; retain IDs 0–23 and claims; verify 32-bit quest mask capacity and unpinned sentinel mapping. Do not make optional achievements prerequisites.
5. Preserve v43 if all state semantics truly fit. A changed persistent layout or meaning requires v44 and explicit v43/older migrations, with active legacy windup/recovery, existing reward, ruin mask, civic and quests preserved. Do not silently reinterpret six historical Warden bytes. Keep FLASH1M detection safeguard, header code and redundant checkpoint protocol; ship working isolated override instructions; automatic detection compatibility remains independent follow-up.

## Authorized baseline alternative — LLVM 17.0.6 (2026-12-11)

Owner authorized controlled reconstruction in lieu of exact historical binary reproduction. This section supersedes only the exact-parent output-hash gate below; all other scope, safety, regression, packaging and native acceptance gates remain. Prefer the exact historical environment if recovered; its compiler revision and executable bundle are not currently pinned in the release records. Do not modify RC36B release assets or use the diagnostic ROM.

1. Verify the downloaded parent ROM and complete source ZIP against the immutable hashes above, ZIP CRC and entry count. Extract two independent clean copies. Preserve the archive and published ROM untouched.
2. Pin the working clang/LLD 17.0.6 bundle, including actual llvm-objcopy, compiler resource directory, Python/Pillow versions, host architecture, executable paths, binary SHA256s and toolchain archive/package identities. Record actual build command, flags, environment and linker map/section sizes. Use the same environment for all parent and candidate builds. Never disable the inherited IWRAM safe-stack assertion.
3. Build both clean parent copies with python3 build.py --packed. Require identical 16 MiB outputs, valid GBA header/CUDO and unchanged FLASH1M safety, and passing inherited memory assertions. Owner-reported initial reconstruction SHA256 is 74afcda79070918e35df40584a4969a7f4f05334d155a4de3533a980defeee6a (7,758,340 differing byte positions versus published ROM); reproduce this fingerprint or explicitly investigate and document any difference before accepting another reconstruction. The published ROM is still the historical reference. Record both hashes, code/data/padding differences where ascertainable, and the reconstructed baseline as a separate artifact, not a replacement release.
4. Run test_fracture.py and the focused parent regressions listed below on the clean reconstructed baseline, including original serializer/migration and checkpoint fallback fixtures. Native boot/Continue/save/cold Continue on an isolated disposable profile must pass on the reconstructed parent before candidate publication; preferably before source edits. Record pre-existing failures with exact assertions; do not excuse new failures as compiler drift. No personal saves. Keep known historical failures separate from new regressions.
5. Once clean deterministic reconstruction, memory/header and focused host gates pass, proceed autonomously with CE5 source implementation in the separate implementation copy; no additional owner authorization is required. Keep the baseline native gate outstanding until executed, and do not publish the candidate until it passes. Rebuild candidate twice (including fresh complete ZIP extraction), require byte-identical candidate ROM output and all applicable candidate host gates. Native candidate acceptance remains separate and required before RC36D.
6. Publish the complete playable 16 MiB RC36C ROM, full source ZIP, SHA256SUMS, validation.json, release notes and pinned build provenance (including how to obtain/reconstruct the exact toolchain and dependency versions). Preserve the runtime delta for audit, not as a substitute for either deliverable. Tag exact release-record commit, redownload and verify all assets. No partial/diagnostic cartridge may be named or released as RC36C.

Current chat backlink: not yet supplied. Original report: system LLVM 23 fails the inherited IWRAM assertion; temporary LLVM 17.0.6 passes parent build and fracture test, but has not yet passed this full revised baseline gate. This is authorization to execute, not a validation receipt or claim of completed RC36C.

## Reproduce exact parent, then build
From an authenticated workstation with gh, Python 3, clang (ARM target), ld.lld, llvm-objcopy, Pillow, unzip and zip available. Prior build environment clang 17.0.0; record actual compiler/linker/objcopy versions; if different output do not proceed as if byte-identical. Use a new directory, not the persistent workspace:
```bash
set -euo pipefail
work="$(mktemp -d "$HOME/rc36c-work.XXXXXXXX")"
cd "$work"
gh release download v1.0.0-rc36b --repo braydio/CUSTODIAN-POCKET --dir "$work"
sha256sum -c SHA256SUMS
unzip -t CUSTODIAN-GBA-v1.0.0-rc36b-source.zip
unzip -q CUSTODIAN-GBA-v1.0.0-rc36b-source.zip -d parent
cp -a parent implementation
cd parent/rc28
python3 build.py --packed
echo '8379c59d3b621cff8b823c0a5a9d25e4a1f0ad01a410485c15c0d3484c840a01  custodian.gba' | sha256sum -c -
cd "$work/implementation/rc28"
# Exact hash check above is for the historical reproduction route only.
# For the authorized alternative, complete the reconstruction gates above instead.
# Implement and test RC36C here, not in parent/rc28.
# After implementation:
python3 build.py --packed
test "$(stat -c %s custodian.gba)" -eq 16777216
python3 test_fracture.py
```
Use the complete ZIP, not GitHub's automatically generated source snapshot or the diagnostic ROM. Preserve packed assets; run specific asset generators when editing their inputs. Update release_version.h, Field Manual, actual build header revision policy, release notes, artwork requirements and tests. Package complete source/assets/test scripts/fixtures under rc28/; begin with parent ZIP contents and overlay changed/new inputs plus docs and evidence. Exclude generated compiler objects/ELF/ROM, transient logs, caches, local config and any personal save; retain original approved synthetic fixtures. Verify ZIP CRC and rebuild from fresh extraction with python3 build.py --packed; compare exact candidate ROM SHA256. Deliver CUSTODIAN-GBA-v1.0.0-rc36c.gba, CUSTODIAN-GBA-v1.0.0-rc36c-source.zip, SHA256SUMS, validation and release notes; keep source delta reconstructable from exact parent and publish release assets from authenticated workstation if connector cannot. Pin release tag to exact release-record commit; redownload and verify assets.

## Acceptance gates
- Focused host fixtures: natural qualifying relay formation/approach, player actual B/L+B and dodge input, normal and distinct second-phase attack, locked telegraphs, line-of-sight and elevation, no repeat hit, meaningful recovery and military interactions, leave/re-entry/death recovery, exactly-once defeat and progression reward, legacy winner behavior, guarded relay destruction, new-game reset and no softlocks.
- Exercise save/load in active windup, recovery, defeat/reward and reset. Generate v43 fixtures with exact RC36B serializer (active Warden and prior victor, pinned/unpinned, ruin/civic/quest fields); retain original v41/v42 fixture tests; migrate to candidate schema if changed, cold host process reload, corrupt newest slot fallback, both bank CRC/commit checks. Do not merely patch version bytes. Keep prior reward and alternate checkpoint valid.
- Run focused RC21, CE1/CE2, RC34D, RC35D/E/F/F.1, RC36A/B, relevant persistence, power/logistics tests. Compare known old assertions against exact baseline: test_regional.py menu_choice==8; test_persistence.py snapshot comparison. Historical RC21 fixture may require version-aware expectations; do not weaken behavioral assertions. Run full inherited suite where practical, track timeouts/failures explicitly. Natural campaign and native FPS/audio/input remain open until observed.
- Native test profile: new disposable directory, copy exact representative 128 KiB fixture as custodian.sav and candidate ROM as custodian.gba. Create empty portable.ini and config.ini in that directory with absolute savegamePath and [override.CUDO] savetype=FLASH1M; start mgba-qt from that working directory. Continue, verify old civic/quest/ruin fields and reward, exercise Warden phase/recovery/defeat, explicitly save, close emulator, inspect both banks/CRC/hash, cold reopen same directory and Continue, confirm exactly-once progression. If Flash unavailable returns, stop and diagnose; never change real save or weaken the guard. No emulator save states as persistence evidence.
- Report ROM/ZIP hashes, exact commit/release URLs, memory budgets, native capture/observations, remaining gaps. Owner native confirmation required before RC36D. Authentic campaign continuity remains unavailable until actual save is recovered and tested on a copy; never publish personal save. RC37 full acceptance not waived.

Next after RC36C candidate acceptance: RC36D regional operations dashboard. This document is an implementation handoff, not a claim that RC36C has been built or tested.
