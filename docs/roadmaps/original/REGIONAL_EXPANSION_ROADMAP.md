# CUSTODIAN: Outpost — Regional Expansion roadmap (approved)

Owner direction: turn the starter outpost into a central headquarters for a distributed industrial economy. All five pillars are in scope; they are not optional suggestions. RC6 regional trade is the foundation. Finish RC7 native artwork refinement first. Release remains a candidate until native mGBA acceptance and human balance tests pass.

## RE1 — Specialized regional industry
- Scrap Field: reclamation/recycling and recovered alloys. Stone Ridge: signal/electronic infrastructure and precision parts. Relic Archive: ancient technology, unique research and advanced recipes. Drainage Basin: pumping and liquid processing; supplies industrial fluids when liquid mechanics are introduced.
- Regional restoration has tangible unlocks, not merely extra trade yield. Introduce finite stock/demand and reasons to export supplies; avoid self-financing infinite exchange loops. Retain legacy scrap/metal/electronics and current trade behavior until migration is tested.
- Tests: each region supplies an exclusive useful output; no duplicate rewards; conservation, accessibility and legacy saves.

## RE2 — Custom depot-to-depot routes
- Player selects both source and destination, typed cargo/filter, shipment size, minimum source reserve and priority; allow pause, recall, and reassignment only when safe.
- Physical route planning uses valid terrain and elevation transitions; cargo remains owned by the shipment until accepted at its destination. Handle full/disabled depots, shared stock, path changes, and in-flight save/load without duplication or loss.
- Tests: two-way transfers, contention, reserves, conservation, deterministic rerouting and checkpoint recovery.

## RE3 — Courier manufacturing and energy logistics
- Construct couriers using manufactured parts, assign vehicles to routes, upgrade cargo capacity; powered charging stations, route range and energy accounting. Stranded couriers retain cargo and support recovery.
- Explicit fleet cap and sparse bounded simulation suitable for GBA memory; no free infinite fleet. Existing routes migrate into an equivalent usable fleet.
- Tests: construction costs, charge/discharge, route reachability, fleet contention, recovery, save/load.

## RE4 — Supply-line defense
- Threats can attack couriers; escort, fortified transport corridors, defensive checkpoints, local patrols and safe-route selection become meaningful. Preserve cargo recovery on disabled vehicles and never silently delete a shipment.
- Distinguish risk from guaranteed failure; enemies use bounded AI and valid crossings. Provide warnings before dispatch and after attack. Difficulty/playability assessed across new-campaign and established-network scenarios.
- Tests: damage and recovery, threat evasion, powered turret defense, blocked paths, escalation, persistent shipments.

## RE5 — Regional operations dashboard
- World map with routes, depots, vehicles, trade stations and risk; stock/demand, priorities, throughput, blocked/underpowered alerts, and regional restoration/unlock status. Readable at 240x160; menus suspend simulation consistently.
- Provide actionable management controls, not just statistics. Avoid unnecessary per-cell RAM arrays and expensive full-map work each tick.
- Tests: all UI operations, nonmutating inspection, bounded resource usage, long sessions and deterministic save/restore.

## Release discipline
- Sequence RE1 -> RE2 -> RE3 -> RE4 -> RE5. Integrate each with native ROM, full source/assets/tests, validation report and local checklist; exact version labels assigned at implementation.
- Preserve RC6/legacy save migration, existing economy, combat, day/night, batteries, research, repair, lighting, exploration and controls. Upgrade schema only when needed and validate redundant checkpoints.
- Keep hardware budget and native performance explicit. Native mGBA boot, audio, cold flash save/load, migration, recovery and FPS remain unverified. Do not call any candidate final until these and human balance gates pass.
