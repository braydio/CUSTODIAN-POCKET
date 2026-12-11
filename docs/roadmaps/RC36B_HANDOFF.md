# RC36B — Environmental Diversity and Exploration: implementation handoff

## Decision
RC36A is accepted as the next development baseline, not as final release acceptance. Published tag v1.0.0-rc36a resolves to c57f659f06da75c04172a488dc0593a8fcc790b3. Owner evidence d1b8e72545b06a82f6737cd0d06846a93592b23c records native mGBA-Qt 0.10.5 launch into Build catalogue with legacy-v090.sav, unchanged 128 KiB save before/after. GitHub release asset digests match the build manifest; owner reports successful redownload. Prior host validation covers original v41 serializer fixtures with pinned/unpinned quest state and v42 roundtrip. No live v41 campaign was supplied. Native cold save/reload and actual campaign migration are open. This is an explicit development-gate exception to the historical RC36A release note, not a waiver of RC37/final acceptance. Do not replace or publish a personal save.

## Exact inputs
- Release: https://github.com/braydio/CUSTODIAN-POCKET/releases/tag/v1.0.0-rc36a
- ROM: CUSTODIAN-GBA-v1.0.0-rc36a.gba, 16777216 bytes, SHA256 f039ad0c8a9a569968590b20ddb6c40a6f0acea87664fd48b177b90c744031c5
- Source: CUSTODIAN-GBA-v1.0.0-rc36a-source.zip, 45752595 bytes, SHA256 73683825d8d14405462087800e19240eb9c99c108de4788ca87b6c675d182a8d
- Preserve v42 if feasible; if persistent fields require a new schema, use v43 with explicit v42 migration and retain legacy paths. Preserve quest IDs 0–19, rewards and pins, civic population and commissioning state, and all inherited inventory, research, military, routes and territory data.
- Workspace save directory: ~/.local/share/custodian-outpost/persistent/ with stable custodian.gba and custodian.sav. Existing staged save is a legacy fixture, not live campaign. Keep backups; perform destructive tests in separate fixture directory.

## RC36B first playable slice
1. Audit existing world generation, region sites, terrain traversal and relic/research predicates before editing. Preserve existing campaign seed/site identities and structures; avoid retroactively obstructing old bases or routes.
2. Introduce bounded, visually distinct regional terrain and meaningful ridge/crossing behavior using actual passability shared by Operator and applicable couriers/enemies. Preserve valid approaches and route safety; no stranded old saves.
3. Add discoverable ruins or guarded exploration points with actual interaction, exactly-once relic recovery, and at least one distinct earned regional research/technology benefit with real gameplay effect. Avoid free repeated rewards, forced quest gating, or decorative-only discoveries. Warden boss phases remain RC36C.
4. Extend Quest Book only where goals reflect new real actions; retain all prior IDs and save semantics. Provide readable discovery/status cues at native 240x160; register actual art contracts, provisional sprites acceptable. Do not block gameplay on parallel art.
5. Retain RC36A civic economy, existing charter trade, route reserves, power, combat and all inherited scope; do not expand world-sized allocations or actor pools without measured budget.

## Acceptance
- Verify input ZIP CRC and both parent hashes, reproduce parent ROM; record changes and tests.
- Focused deterministic fixtures: region generation/site stability, terrain/crossing legality and existing route traversal, reachable ruin interaction, repeat reward rejection, guarded site and meaningful tech unlock, new-game reset, quest preservation and old-save compatibility.
- Exercise RC36A settlement production/reserves/power/risk, RC35F.1 quests, RC35F standing orders, and other inherited focused suites. Track known baseline failures test_regional.py menu_choice==8 and test_persistence.py snapshot comparison; distinguish new failures from inherited failures. Full historical regression remains open until performed.
- Save migration: generate representative v41 with exact RC35F.1 serializer and v42 with exact RC36A serializer; use disposable copies for host and native tests. Verify fields and alternate checkpoint recovery; cold save, exit and reload on native emulator. If actual campaign is recovered, back up and test a copy without publishing personal save. Never treat a synthetic fixture as actual campaign.
- Build packed 16 MiB GBA; clean archive byte-identical rebuild, ZIP CRC, ROM header/Fracture tests; report EWRAM/IWRAM and native timing where measured. RC36A EWRAM 250676, IWRAM code 21624 + BSS 2344, safe headroom 608 bytes. Do not assume extra budget.
- Publish complete RC36B cartridge/source ZIP/checksums and validation/release record to GitHub; verify downloaded digests. If binary upload unavailable, provide verified local artifacts and exact authenticated workstation handoff; do not claim publication.
- Native owner check: launch, Continue staged disposable v42 campaign, save, exit, cold reload, check prior civic/quest state and new exploration behavior; record before/after hashes, emulator version and commit evidence. Keep RC37 full acceptance outstanding. No RC36B build is claimed by this handoff.

Next after RC36B candidate acceptance: RC36C Warden progression.
