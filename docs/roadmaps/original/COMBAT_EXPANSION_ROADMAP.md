# CUSTODIAN: Outpost — Combat Expansion roadmap (approved)

**Scope status:** Owner approved, 2026-11-26. CE1–CE5 and the six enemy archetypes below are committed scope alongside RE1–RE5 in `REGIONAL_EXPANSION_ROADMAP.md`. This is a planning lock, not evidence that any CE milestone has been implemented. Current baseline: RC8 / RE1, save version 5, 16 MiB cartridge. Final release acceptance remains open.

## Design pillars
- Deliberate, responsive melee combat with readable threats, distinct enemy roles and meaningful counterplay, rather than constant swarms or health-only enemy variants.
- Maintain the ancient-industrial art direction, existing four-stage combo and eight-direction locomotion. Use native-scale sprites, deliberate silhouettes, coherent animation, readable attack telegraphs and consistent ground anchors.
- Combat supports the industrial economy: enemies supply specialized salvage, and regional threats create reasons to establish defensive outposts and protect logistics.

## CE1 — Combat Foundation
- Keep the four-stage B light-attack combo, buffered inputs, collision-aware stance drift and synchronized impacts. Add heavy attacks, directional dodge with brief invulnerability, stamina costs and recovery, weight-dependent stagger/poise and knockback, hit-stop, sparks/debris, readable windups and punishable recovery windows.
- Proposed bindings to validate: A tap interact / hold + movement sprint; B tap light / hold heavy; L + direction dodge / tap utility or equipment; R contextual actions; Select construction; Start pause. Avoid delayed light attacks, double-triggered heavy attacks, accidental utility menus and sprint-release interactions. Preserve construction/menu bindings.
- Begin proper animated Sentinel and Stalker asset production. Do not claim new enemy clips are implemented until imported and reviewed.
- Acceptance: responsive input and combo transitions, valid hit windows, collision-safe evasion and knockback, stamina/poise limits, no invulnerability abuse, pause and deterministic checkpoint behavior. Verify impact timing and feel in mGBA when available.

## CE2 — Hostile Diversity
Implement distinct sprites/animation and behavior for the following units (Warden boss implementation belongs to CE5):

| Archetype | Role and behavior | Proposed salvage |
|---|---|---|
| Relic Sentinel | Standard melee patrol; detects, pursues, telegraphs strikes | Actuator |
| Stalker | Fast mechanical hunter; circles, lunges and retreats; threatens couriers | Servo assembly |
| Bastion | Slow armored assault unit; breaks walls; vulnerable during recovery | Armor plating |
| Watcher | Reconnaissance drone; detects industry and alerts allies or initiates incursions | Sensor array |
| Lancer | Ranged suppression; keeps distance, telegraphs projectiles; cover matters | Energy emitter |
| Relic Warden | Unique regional guardian; guards restricted sites and technology | Relic core |

- Provide distinct movement, attack, recovery and damage feedback. Navigation, projectiles and alert propagation must be bounded and respect terrain, elevation and cover as appropriate.
- Acceptance: each archetype has demonstrably different counterplay; no persistent stuck encounters; stable mixed enemy simulations; no duplicate death rewards; valid collision and save restoration.

## CE3 — Equipment & Armaments
- Manufacturable melee and ranged weapons, armor, equipment slots and enemy salvage. Give each salvage type an industrial purpose: actuators for mechanical equipment, servos for courier upgrades, plating for defenses, sensors for reconnaissance, emitters for weapons, cores for unique technology.
- Integrate with fabrication, regional resources and the utility/equipment interface. Keep costs, capacities, unlocks and combat differences readable at 240x160.
- Acceptance: exact resource accounting, no duplication through equip/unequip or save/reload, equipment-dependent behavior, existing manufacturing and repair regression coverage.

## CE4 — Territorial Conflict
- Regional patrol territories and industrial-activity-driven awareness, not indiscriminate global spawns. Threat states: Dormant -> Aware -> Contested -> Hostile -> Siege. Reconnaissance, ambushes, shipment interdiction, coordinated attacks and heavier assaults should escalate with readable warnings and opportunities for counterplay.
- Population direction: deployment area rare Sentinels; Scrap Field Stalkers/scavenging machines; Stone Ridge Watchers/Lancers; Relic Complex Bastions/Wardens; Drainage Basin ambushing Stalkers.
- Integrate with RE4 Supply-Line Defense: actual courier damage, cargo recovery, escorts, fortified corridors, powered checkpoints, local patrols, route risk and safe-route selection. No silent cargo deletion or duplicate rewards.
- Acceptance: fair threat escalation, safe paths and valid ambushes, bounded AI, defensive counterplay, recoverable cargo, persistent regional state, fresh-campaign and established-network multi-night tests.

## CE5 — Relic Wardens
- Unique regional bosses with recognizable phases, telegraphed attacks, recovery windows and distinctive art. Defeating a Warden unlocks guarded territory and exclusive technology rewards, including relic cores.
- Acceptance: reliable encounter entry and reset, fair defeat/recovery, exactly-once progression rewards, deterministic persistent boss status and no permanent progression softlocks.

## Integration order and gates
- Preserve RE1 -> RE2 -> RE3 -> RE4 -> RE5 and CE1 -> CE2 -> CE3 -> CE4 -> CE5 as separate ordered tracks. RE1 initial implementation is complete in RC8. RE2 and CE1 are next eligible milestones; exact release labels/interleaving are implementation decisions. Begin CE1 alongside Sentinel/Stalker art; complete relevant courier engineering and hostile behavior before shared RE4/CE4 integration. Do not count shared work twice or silently remove scope.
- Reclaim external RAM before expanding the active entity population. RC8 report: 246,096 of 262,144 bytes EWRAM used (15.7 KiB free); keep explicit fixed pools, bounded navigation/projectile work and measured memory headroom. Avoid unbounded per-cell allocations. Preserve existing world, controls, economy, research, battery/lighting, raids, repair, exploration and legacy save migration unless explicitly revised and tested.
- Each implementation milestone requires native ROM, full source/assets/tests, validation report, local acceptance instructions, relevant inherited regression tests and a clean reproducible rebuild. Test versioned redundant save recovery and deterministic continuation when state changes.
- Current outstanding gates: complete inherited RC8 regression rerun, native mGBA boot/input/audio/cold flash save-load/migration/recovery/FPS, and human gameplay balance. Host tests do not establish native compatibility. Do not mark v1.0.0 released until critical acceptance gates pass.
- Exact balancing values, enemy counts, stamina/poise costs, heavy-attack timings, equipment recipes and boss phase details remain implementation and playtest decisions, not pre-approved numerical targets.
