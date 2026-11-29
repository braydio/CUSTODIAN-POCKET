# Playtest finding: raid agency (RC33D)

Owner feedback, 2026-11-29: night raiders rushed a battery, disabled it and withdrew before the Operator could respond. Intensity and difficulty felt fine; attacking and defending should feel as though player decisions influence the outcome.

## Early-game reference scenario
Reported infrastructure: four solar arrays, one extractor, one metal fabricator, one electronics fabricator and one storage building for each material/production line; battery present and attacked. Exact layout, battery count, stock, research, defenses, raid composition and campaign time are not supplied. Do not assume the player owns turrets, military units or advanced fortifications. Use this as a starter industrial-base fixture; build a representative layout rather than claim reproduction of the exact save.

## Source audit
The preceding RC33D inspection identified short approach distances (four to seven tiles beyond the target footprint), notification at deployment, eight-tick ordinary structure-attack windup and immediate objective-success withdrawal for Dominion operations. Existing enemy damage can cancel windup. These are candidate causes, not a reproduction of this particular raid.

## Proposed RC33E — Raid Agency & Combat Readability
Preserve raid intensity, enemy HP, damage, numbers, strategic targeting and finite reserves by default. Do not simply nerf the raid.
- Give useful advance warning and direction/sector clues; avoid omniscient target disclosure without appropriate intelligence. Use compact nonblocking HUD cues.
- Provide a readable approach and interruptible structure-strike windup, with committed attack targets and observable recovery windows. Initial tuning targets: approximately 5–8 seconds of warning/approach and 0.7–1.2 seconds of ordinary structure windup, subject to actual playtesting.
- Allow Operator engagement, attack interruption, obstruction and pursuit to materially affect objective damage or survival. Existing defenses and commanded units should amplify, not replace, early-game personal intervention. Preserve rational hit-and-run withdrawal.
- Report actual objective saved/damaged/disabled and enemy outcome; do not credit interventions that did not happen.
- Apply the same principle to offensive engagements later: visible objectives, meaningful choices, counterplay and strategic consequences. Full territorial warfare remains RC34C/D and RC35.

## Acceptance
Compare a representative early-game base with otherwise identical conditions: ignored raid; timely Operator intervention; and prepared defensive infrastructure (separate later-stage variant). The ignored raid should remain dangerous. Timely intervention must measurably change at least one meaningful outcome: battery HP, disablement, attacker losses, or withdrawal. Do not require advanced construction to obtain the first defensive win. Verify approach cues, strike interruption, withdrawal, dawn cleanup, save/load, finite reserve accounting, existing raid/convoy/gate/fortification regressions, memory and native timing. Human playtesting remains pending; record reaction window and actual damage rather than claiming success from host fixtures alone.

RC33E is a proposed focused correction before RC34A; fluids and all other master-roadmap commitments remain in scope. No gameplay changes have been made by this document.

## Additional playtest finding — physical continuity

Owner reports enemies appeared on top of the battery, punched it several times, took two steps away, then apparently teleported home. This is observed behavior, not yet a confirmed code-level diagnosis. Audit ordinary night raids and Dominion operation paths separately, including spawn selection, visibility, target adjacency, withdrawal completion, dawn cleanup, timeout cleanup and reserve refunds.

### Required raid lifecycle
- Mobilize at a plausible reachable staging location outside the player's currently visible area, away from the objective and occupied cells. Prefer a real hostile hold/camp or world ingress when available. Do not spawn directly at the battery; if no valid staging location/path exists, defer the operation rather than teleport around obstacles.
- Travel along collision- and elevation-valid paths; walls, gates, terrain, patrols and player interception must matter. Telegraph the approach through available intelligence; no free omniscient tracking.
- Commit to readable sabotage strikes; allow the Operator to interrupt, damage, pursue or force a retreat. Preserve existing damage and raid strength by default.
- Withdraw physically to a reachable return/staging point. Never visibly disappear due solely to success, a timer, dawn, or stepping away from the objective. If blocked, reroute or remain in a bounded stranded/engaged state; do not award a successful return or replenish reserves without actual qualifying arrival. Offscreen retirement is permitted only after reaching a valid exit/return point and meeting visibility and accounting conditions.
- Save and restore the operation phase, position, destination, damage and reserve ownership without duplicated forces or unexplained relocations. Respect existing fixed pools; do not increase enemy counts to compensate.

### Additional acceptance
In the owner's representative early-game base, follow raiders continuously from detection through approach, strike and withdrawal. Repeat with obstructed approach, intercepted retreat, dawn during contact, a timeout, and save/load mid-retreat. Assert no visible pop-in/pop-out or impossible traversal; objective damage and attacker outcomes must be recorded; reserve refunds require actual return. Confirm with native playtesting separately. These requirements extend RC33E; full enemy camp expansion stays on RC34C/D.
