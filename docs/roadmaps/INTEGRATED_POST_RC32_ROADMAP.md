# Integrated post-RC32 roadmap

The owner confirms that 3D-authored artwork is additive, not a replacement for prior gameplay scope. Preserve all original RE1–RE5 and CE1–CE5 requirements in [Regional Expansion](original/REGIONAL_EXPANSION_ROADMAP.md) and [Combat Expansion](original/COMBAT_EXPANSION_ROADMAP.md), alongside the [3D artwork roadmap](../art/3D_PRERENDERED_STRUCTURE_ROADMAP.md). Original documents are historical scope records, not current status reports.

| Target | Gameplay | Parallel art |
|---|---|---|
| RC33 | Refinery, heavy manufacturing, regional warehouse, logistics terminal, power station, substation, reinforced walls and heavy gates, independent production queues | Operator-matched 3D export pipeline; pilot assembly plant, warehouse and workshop; new buildings where practical |
| RC34 | Dominion camps, convoy escorts, occupation/reclamation, counteroffensives and intelligence history | Military and Dominion architecture |
| RC35 | Larger bounded military pools, specialized units, formations, combined arms and equipment | Vehicles, infantry, enemy and weapon-bearing animations |
| RC36 | Living settlements, exploration, regional specialization and environmental activity | Civilian structures, scenery and effects |
| RC37 | Optimization, campaign and economy balancing, release acceptance | Visual coherence, collision and performance |

## Retained scope and refinements
- Regional exclusive outputs, reclamation, precision parts, ancient recipes, finite stock/demand and Drainage Basin liquid processing; multi-stage conveyors, pipes and pumps.
- Custom cargo routing, vehicle manufacturing, power and cargo conservation, recovery, road and bridge logistics, improved traffic and navigation, reinforced foundations and infrastructure damage/repair.
- Persistent territorial intelligence, enemy reconnaissance and escalation, defended convoys, meaningful counterplay, all six enemy archetypes, distinct equipment/salvage, Warden phases and exactly-once progression.
- Actionable regional dashboard and stock/demand/throughput/blocked warnings; routine notifications outside center screen.
- RC32 limits remain: shared queue, three military units, eight field slots, four-crate convoy batches and solid bunkers. Increase limits only after resource-budget checks.

Use intermediate releases rather than drop requirements. Retain editable 3D masters, export scripts, sprites, native ROM, full source, cumulative guide, tests and validation. Complete inherited tests (including RC25 timeout), native mGBA boot/input/audio/FPS, cold save/load, migration, interrupted-save recovery and human balance before final release. Preserve old saves. Continue GitHub and chat release delivery; the existing repository backup is delta-based, not yet a standalone checkout.
