# RC36D — Regional Operations Dashboard (preimplementation plan)

Status: planned, not ready for implementation. Workstream: rc36d-regional-operations. Authoring chat URL not supplied. Owner requested next complete playable cartridge and complete source. This planning record does not waive the owner native RC36C confirmation gate in RC36C_HANDOFF.md.

## Exact parent and dependencies
- RC36C source ZIP and cartridge pinned in [recovery receipt](../../releases/rc36c/RECOVERY.md), [checksums](../../releases/rc36c/SHA256SUMS) and [independent validation](../../releases/rc36c/validation-recovery.json). Complete binary assets are not yet published. Stage them using [stage-release.sh](../../releases/rc36c/stage-release.sh); complete original toolchain provenance and native candidate acceptance before starting implementation.
- Use the verified complete archive, not a historical delta alone. Reproduce the exact owner ROM using pinned LLVM 17.0.6 or explicitly authorize a documented reconstructed baseline; the independent Swift LLVM 17.0.0 build is deterministic but not byte-identical.
- No personal saves; use disposable fixtures only. Preserve all RC36C Warden and v44 semantics.

## First playable slice
Extend existing command_rc20.h (report authority), command_ui_rc20.h (six-tab UI), persistence.h (pause/menu navigation), ui_rc4.h (existing route, fleet and territory editors). Current report already exposes depot stock, power, nominal recipe rates and blockers, route status and civic status. Do not build a parallel logistics economy or persistent telemetry store.
- Map: keep sector selection, actual route traces, ownership, threat/intelligence freshness and relay/Warden status. Make selected sector and next action readable. Do not expose unknown enemy intelligence.
- Industry: distinguish stock from desired demand, theoretical ready rates from measured delivery totals, and off/damaged/unpowered/starved/full states. Show meaningful shortage and existing target information; use actual simulation conditions.
- Fleet: select each real route, show source/destination, enabled/active state, stock/cargo, priority, destination or sector target, delivered units, blocked/charging/disabled reasons; jump into existing selected route editor/fleet editor and back without resetting selection. Reuse supply_edit, supply_toggle and supply_recall, preserving in-flight cargo and stock invariants.
- Sites/Civic: show restoration deliveries, discovered/licensed state, specialist stock, settlement readiness and valid existing action. Preserve finite contracts and earned benefits.
- War: preserve guarded relay/phase and readiness, expose existing management actions with their locality/precondition checks. Avoid remote placement or resource mutation by simply viewing reports.
- Native layout 240x160: clear labels and visible button prompts, no overlap with footer, D-pad and Select navigation consistent with categorized command menu; pause semantics preserved. No new art families needed for UI-only first slice. Carry broader onboarding/economy/control refinements only where measured and relevant, document remainder.

## Gates
- First establish current RC36C baseline tests; test_rc20.py has a pre-existing obsolete menu_choice==9 assertion after stock and route assertions pass. Update navigation to the current real categorized entry and six-tab structure, not weaken behavior. Preserve encoded state on view/back, only explicit valid actions mutate.
- Test empty/unbuilt regions, multiple depots, no power, paused/off/damaged/blocked factories, route targeting full and in-transit stock, source/destination validity, active route/recall, disabled/stranded vehicle, unknown intelligence, settlement and Warden state. Verify selected route editor/return and menu pause via actual input. Native scale capture all pages.
- Maintain schema v44 if no persistent changes; no new actor/world arrays. Measure candidate EWRAM, IWRAM and frame timing; never weaken inherited stack assertion. Regress RC21/CE1/CE2, RC34D, RC35B/F, RC36A/B/C, navigation, logistics and checkpoint migration/reload. Full suite where practical; disclose old failures.
- Complete packed 16 MiB game, clean archive reproducible rebuild, full source ZIP, SHA256SUMS, validation, build provenance, release notes and direct release asset links verified by redownload. Native candidate testing and owner acceptance remain distinct. No diagnostic cartridge substitute. RC37 full release acceptance follows the existing roadmap.

Publication inputs: recovery receipt, SHA256SUMS, validation-recovery.json, stage-release.sh (all committed together). Full binary assets and native receipt outstanding, so this record is explicitly not a ready implementation packet.
