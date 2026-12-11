# CUSTODIAN: Outpost — Master development roadmap

Last recorded predecessor: RC35F.1 — The Operator's Quest Book (2026-12-10). Exact RC35F parent verified; final ARM packed build and Fracture checks passed; focused quest host fixture passed before minor heading/spacing refinement; v41 with v40 migration tested. Final host rerun timed out, native acceptance, advanced quest coverage, full regression, clean rebuild and natural campaign pending. RC36A is a built host-verified candidate pending owner acceptance; original RE1–RE5 and CE1–CE5 authoritative.

## Vision and working rules

A native GBA ancient-industrial frontier civilization simulator: the Operator physically explores, fights, builds, maintains and commands an interconnected regional economy. Industry, logistics, power, territorial warfare and exploration must have meaningful consequences. Avoid cosmetic-only systems, central-screen routine alerts and unbounded world-sized simulation allocations.

Gameplay and 3D artwork proceed in parallel. Update [ARTWORK_DEPENDENCIES.md](ARTWORK_DEPENDENCIES.md) at every feature slice with real building/actor contracts. Keep stable asset IDs, provisional sprites where needed, editable masters, calibrated render settings, review evidence and explicit host/native integration state. Do not invent artwork-thread progress.

## Established baseline

RC27–29: physical ammunition convoys, local enemy interdiction, observed convoy intelligence and bounded raiding parties.
RC30–31: Dominion carrier supply, four recoverable wrecks, forward command posts.
RC32: six military structures, specialized local inventories, tower surveillance and repairs.
RC33A: batch refinery and heavy manufacturing.
RC33B: regional warehouse, power station, substation and logistics terminal.
RC33C: reinforced walls, heavy gates, armored roads, persistent repairable breaches.
RC33D: three concurrent paid jobs across stations within existing global three-unit cap; up to eight custom local output targets; workshop maintenance using unreserved scrap and surplus power; optional night reserve policy; inspection-time infrastructure counts. No region-wide stock targets, repeat-order queue, general alert history or new dispatch planner. Prior RC33D run was reconstructed from RC33C; binary identity with the lost run is unknown.

RC33E: faster movement and shorter light recovery, physical offscreen raid staging, mobilization/directional warning, interruptible locked strikes, dawn withdrawal, offscreen arrival guard and persistent raid state. See [RC33E release](releases/rc33e/RELEASE.md) and [validation](releases/rc33e/validation.json). Prepared-defense and natural campaign cases, native timing and clean rebuild remain pending; blocked retreat remains bounded and full camp routing remains RC34C/D.

RC34A: directional water pipes, powered shoreline pumps, passive tanks and wet refineries using actual water terrain and conserved local buffers. Authored Drainage Basin chain produces metal; v33→v34 migration and RC32–RC33E focused regressions passed. See [release](releases/rc34a/RELEASE.md) and [validation](releases/rc34a/validation.json). Pressure, split outputs, multiple fluids and liquid cargo are not implemented; regional specialization remains RC34B.

RC34B: commissioned local regional recipes within 12 Manhattan tiles of sites, all 48 existing finite authored-world trade deliveries verified; manual machine power controls, belt/pipe/junction rotation, twelve solid splitter configurations and movement tuning to 135/240 px/s. See [release](releases/rc34b/RELEASE.md) and [validation](releases/rc34b/validation.json). No additional transportable specialist commodity type, replenishing regional market or fluid branching yet. Dedicated assembly/service-toggle acceptance and native balance remain pending.

RC34C: Dominion supply hubs, forward camps, physical carrier resupply, optional Sentinel escorts, persistent 16-event notification history and melee target brackets. Corrected the stale RC26 title label via centralized release_version.h. See [release](releases/rc34c/RELEASE.md) and [validation](releases/rc34c/validation.json). Final focused host suite and byte-identical clean rebuild passed; inherited targeted suites passed before title-only correction. Full escort navigation, ranged targeting and expanded territorial intelligence remain follow-up scope.

RC34C.1: Outpost Command usability update; six task categories plus save/settings, 21 direct destinations, nested Back behavior, quick save, direct resume, seven help topics, corrected strategic version labels and new quick-start guide. v36 unchanged; focused UI and RC34C host regressions passed, clean rebuild byte-identical. See [release](releases/rc34c1/RELEASE.md) and [quick start](releases/rc34c1/QUICK_START.md). UX-07 initial delivery; legacy screen simplification and unlock-aware discoverability remain follow-up scope.

RC34C.2: power viewing overlay, local electrical network selection, battery charge bars and actual allocation-state markers; 22 direct command destinations; grid report and estimated nighttime endurance. Same v36 save schema, no new EWRAM, four focused host suites and byte-identical clean rebuild. See [release](releases/rc34c2/RELEASE.md), [quick start](releases/rc34c2/QUICK_START.md) and [validation](releases/rc34c2/validation.json). Native playtesting pending; exact per-grid battery flow watts and surplus service attribution remain follow-up work.

RC34C.3: reconciled canonical RC34C.2 and two separately produced Power View variants. Exact canonical reconstruction matched its published ROM hash; inherited gameplay retained, combined battery flow marks and grid-local planning report, local/pinned highlighting, same v36 save. Four focused host suites passed; final power fixture passed after presentation refinement. See [release](releases/rc34c3/RELEASE.md), [quick start](releases/rc34c3/QUICK_START.md) and [validation](releases/rc34c3/validation.json). This was the consolidated predecessor to RC34D. Historical RC34C.2 variants remain intact. Exact measured per-grid flow and service attribution remain open.

RC34D: persistent vacant claims, military influence, stock-gated camp retaliation, five threat labels and sector-tagged history. [Release](releases/rc34d/RELEASE.md). Independent escalation AI, physical long-distance deployment and natural campaign balance remain open.

RC35A: exact outbound/return admission, surplus charging at both endpoints, unpaved following, alternating equal-priority iteration, fixed safe-route sector boundaries. [Release](releases/rc35a/RELEASE.md). Cargo modules, pool expansion, new crossings, full traffic acceptance and exact service telemetry remain open.

RC35B: stopped supply routes can configure destination stock targets; zero retains unlimited delivery. Full batches only; inbound cargo counts toward target and managed route capacity. No global demand registry or dynamic source selection. Parent source SHA matches RC35A validation. [Release and reported validation](releases/rc35b/RELEASE.md). Save v38; v37 migration reported passed. Combined arms was not delivered by this release.

RC35C: live eight-stage structure-presence checklist, Start/Select shortcut, Journal objective, contextual machine help with live recipe and diagnostic advice, 23 command destinations. [Release](releases/rc35c/RELEASE.md) / [validation](releases/rc35c/validation.json). Full connectivity and route diagnostics, deeper guided progression and beginner testing remain open. RC34C2 rerun timed out.

RC35C.1: The Fracture opening cinematic, provisional authored procedural art, native ARM build and focused checks passed; native playback/audio and clean rebuild pending. [Release](releases/rc35c1/RELEASE.md).

## Additive owner roadmap expansion (2026-12-09)

[Detailed requirements and acceptance gates: Experience and Ascendancy](docs/roadmaps/ASCENDANCY_AND_EXPERIENCE.md). RC35D Combined Arms and RC35D.1 clarity first slices delivered; RC35E and RC35F first slices delivered; RC35F.1 Quest Book first slice delivered; RC36A is next gameplay milestone; existing RC35E/F, RC36 and RC37 scope stays intact. Cinematic remaster is parallel, not a gameplay dependency. RC35D.1 adds a dedicated clarity/flow pass; UX-11–15 become continuing acceptance requirements. RC38A–E are proposed endgame expansion labels, not a reason to delay existing acceptance gates.

- RC35C.2 / CIN-001 — The Fracture: Cinematic Remaster; camera-matched authored 3D city, actual Lattice, physical destruction, original soundscape, ~12 seconds, 240×160 export and native review.
- RC35D.1 / UX-11–15 — Outpost Command: Clarity and Flow; exhaustive screen audit, task-oriented architecture, terminology, consistent native layouts, progressive disclosure, real chain diagnostics, beginner task tests and documentation.
- RC38 / ASC-01–05 — Ascendancy: earned industrial and strategic supremacy, remote operations and autonomous defense, backed by actual regional capacity and logistics.

## Rolling playtest improvements (2026-11-29)

Owner feedback from ongoing play: machine on/off controls, rotation of placed transporters, remaining directional splitter variants, notification history, combat targeting reticle, and movement feeling slightly too fast. These are tracked improvements; UX-01/02/03/06 have initial implementations in RC34B, while UX-04/05 have initial implementations in RC34C. Fold them into the existing release sequence alongside the main feature work; no separate blocking polish milestone. Exact UI bindings, speed values, missing variants and save representation are implementation decisions after checking the current source.

| ID | Target slice | Requirement and acceptance |
|---|---|---|
| UX-01 | RC34B | **Machine on/off:** contextual enable/disable for applicable industrial machines, including pumps and fabricators; manual off distinct from damaged, unpowered, reserve-policy paused or target-limited. Release operating power demand where appropriate, preserve inputs, output, paid work and progress, save the preference, resume safely. Passive infrastructure and safety systems retain explicit appropriate semantics. |
| UX-02 | RC34B | **Rotate placed transporters:** use existing contextual controls to rotate belts/pipes and directional logistics components, with clear port/direction preview and all legal orientations. Preserve buffered cargo, ownership and placement; reject or defer unsafe changes where a transfer is in progress. Recompute connections and routes; no material duplication, loss or invisible orientation. Save/load the new orientation. |
| UX-03 | RC34B / RC35F | **Complete directional splitters:** inspect existing splitter/merger variants, add missing legal cardinal input/output configurations including mirrored and rotated variants as needed, clear arrow indicators and fair bounded routing when outputs are blocked. Preserve capacity and cargo accounting. Solid-material transport first; fluid branching is a separate related extension, not implied by solid splitter completion. |
| UX-04 | RC34C/D | **Notification history:** compact accessible event log, using a bounded ring buffer and concise event records (time/day, severity, event kind, region/position where available). Capture raids, damage, shortages, research, deliveries and important production events. Coalesce repetitive messages; preserve nonblocking HUD cues. Decide and document save persistence and retention limits; provide readable history at 240×160 without adding a required new button chord. |
| UX-05 | RC34C / RC35E | **Combat targeting reticle:** subtle indicator of actual selected/reachable target or attack direction; obey visibility, range and facing rules; distinguish aim from confirmed contact, avoid revealing unseen enemies or introducing automatic hits. Validate with multiple targets, obstruction, melee and supported ranged attacks. |
| UX-06 | RC34B | **Movement fine-tuning:** modestly reduce RC33E walking/sprinting speed as indicated by playtest feedback; measure against current nominal 150/270 px/s baseline, retain next-tick response, diagonal normalization, collision sweep, terrain/road effects and camera responsiveness. Initial tuning may favor a small reduction rather than revert all RC33E gains; exact values subject to human playtest. Do not change global simulation cadence. |

| UX-07 | RC34C.1 / RC35C | **Menu architecture and discoverability:** owner reports menu sprawl and unclear terminology. Audit all entry points and nested navigation; consolidate into task-oriented destinations (industry, logistics, military, map/intelligence, inventory/research, journal/settings), add visible button prompts, breadcrumbs, consistent back behavior, plain-language labels and concise contextual explanations. Provide direct local actions where appropriate; avoid hidden Select cycling as the only access to essential features. Retain existing functionality and controls, simulation pause semantics and save compatibility. Ship a short current-version quick-start/menu map; reconcile obsolete historical instructions in the cumulative manual. Test actual navigation at 240×160 and with a beginner playtest. Roll out incrementally alongside territorial warfare and logistics. |

| UX-08 | RC34C.2 / RC35C / RC35F | **Power overlay:** live allocated watts, generator output, off/reserve/disabled/unpowered states and actual connected-grid highlighting. Initial implementation host-verified in RC34C.2. |
| UX-09 | RC34C.2 / RC35C / RC35F | **Grid and battery report:** independent grid generation, demand, allocated load, usable battery charge/capacity, charge/discharge bank counts, rate and estimated endurance. First cut host-verified; exact grid-local charging/discharging watts, surplus service attribution and more accurate endurance forecasting remain open. |
| UX-10 | RC34C.2 / RC35C / RC35F | **Persistent state readability:** battery bars and small structure state markers in normal play; overlay distinguishes additional states. First cut host-verified; native readability and art integration review pending. |

Keep these IDs stable and record implementation and test evidence in the corresponding release notes/validation. Advance regional specialization, Dominion infrastructure, and combined arms as scheduled. If a quality item proves larger than expected, carry its outstanding portion explicitly into the next appropriate slice rather than pause feature delivery. Register revised artwork/animation/UI contracts only when the actual runtime changes are known.

## Historical delivery and remaining release sequence

### RC33E — Operator experience and combat responsiveness (host-verified candidate)

Preserve difficulty while making defense and attack decisions matter. Prioritize actionable advance warning, readable interruptible strikes, meaningful Operator intervention and accurate outcome feedback; validate against the owner's early-game industrial base. See [playtest finding and acceptance criteria](docs/roadmaps/PLAYTEST_RAID_AGENCY.md). Expand this slice to locomotion, contextual controls, punch/attack timing, combo buffering, camera response and nonblocking feedback. Measure before/after and preserve world cadence. See [Operator experience specification](docs/roadmaps/RC33E_OPERATOR_EXPERIENCE.md). This proposed correction precedes RC34A without displacing fluids or territorial warfare.

### RC34 — Fluids, regional industry and living frontlines

- RC34A (host-verified candidate): water-only fluid foundation; constructible pipes, powered pumps and tanks; explicit source/input/output ports; physical connectivity and direction rules, bounded transfer, conservation, capacity, blocked/disabled behavior, demolition safeguards, persistent storage and migration. Start with one useful fluid (proposed water) and one actual consumer/recipe; no fake liquid overlays. Inspect encoding, save budget and existing terrain first. Drainage Basin is the intended regional source; if full regional access is not yet viable, a testable local source is acceptable for this first slice, with regional integration tracked in RC34B. Register art contracts.
- RC34B (host-verified candidate): delivered initial UX-01 machine controls, UX-02 transporter rotation, UX-03 twelve solid splitter patterns, and UX-06 movement tuning alongside regional local recipe specialization. Additional distinct transportable specialist commodities and regional replenishing markets remain follow-up RE1 scope. Specialize regional production (Scrap Field reclamation and recovered alloys; Stone Ridge precision parts/electronics; Relic Archive ancient recipes/technology; Drainage Basin pumping/liquid processing). Finite stock/demand, meaningful exports, restoration unlocks, conservation, anti-infinite-exchange safeguards. Extend fluid-dependent production in tested steps, not arbitrary resource proliferation.
- RC34C (initial delivery recorded): begin UX-04 notification history and UX-05 combat reticle alongside Dominion forward camps/strongholds that require delivered stock and reserves; bounded escort groups, defended shipments, scouting and ambushes, local patrols and safe-route selection. Make enemy logistics matter to expansion. Preserve disabled cargo recovery.
- RC34D (initial delivery recorded; remaining scope): complete UX-04 notification history as appropriate alongside persistent occupation/reclamation, territorial counteroffensives, escalation Dormant → Aware → Contested → Hostile → Siege, historical intelligence and actionable warnings. Integrate forts, roads, repair, surveillance and economy. Test actual natural campaigns, not only injected combat fixtures.

### RC35 — Combined arms and logistics at scale

- RC35A (initial delivery recorded; remaining scope carried forward): close remaining UX-03 transport configurations if needed; reclaim memory and measure native frame cost before expanding fixed military/courier pools. Improve route contention, elevation transitions, valid crossings, range/energy, charging and recovery, capacity upgrades, safe reassignment and dispatch risk. No silent cargo deletion. Improve friendly military gate access and logistics routing as supported.
- RC35B (delivered candidate): stock-driven logistics, not combined arms. See established baseline above.
- RC35C — Industrial Approachability (first slice delivered; remaining scope): guided objectives, contextual machine help, actionable diagnostics and simplified navigation. Prioritize teaching the actual production chain, power, logistics and progression; preserve existing controls and functionality. Close remaining UX-07 discoverability work and improve UX-08–10 explanations without claiming exact service telemetry.
- RC35D — Combined Arms ([first slice delivered](releases/rc35d/RELEASE.md); remaining scope): mixed Vanguard/Siege screening, siege objective priority, distinct convoy escort positions, stock-aware resupply and clearer unit-order UI are host-verified. Outstanding: specialized units, formations, escort/patrol/attack/defend coordination, meaningful manufacturing, ammunition, power and repair costs. Larger armies only after measured budget; current recorded cap three. Retain territorial escalation and supply-defense follow-up.
- RC35D.1 — Outpost Command: Clarity and Flow ([first slice delivered](releases/rc35d1/RELEASE.md), UX-11–15 ongoing): reorganized 51 building selections, explicit costs/locks, 23 task links, terminology and directed scrap path; remaining legacy screen, production chain and beginner validation: see [expanded specification](docs/roadmaps/ASCENDANCY_AND_EXPERIENCE.md); review all menus/build selectors, simplify wording and navigation, improve real chain diagnostics and native beginner acceptance. Incremental fixes may ship earlier.
- RC35E — Equipment and combat ([first slice delivered](releases/rc35e/RELEASE.md); remaining scope): Servo Greaves, read-only ranged aim bracket and equipment clarity delivered; v39 with v38 migration host-verified. Outstanding: refine UX-05 ranged targeting; melee/ranged manufacture, armor and slots; actuators, servos, plating, sensors, emitters and relic cores with actual economic use. Validate four-stage combo, heavy attack, dodge, stamina, poise/stagger, impact timing and input conflicts against CE1. Preserve all six CE2 archetypes: Sentinel, Stalker, Bastion, Watcher, Lancer, Warden; distinct counterplay, bounded navigation/telegraphs and exactly-once salvage.
- RC35F — Industrial management and remaining logistics ([first slice delivered](releases/rc35f/RELEASE.md); remaining scope): standing class-based repeat orders at dedicated factories, sector-wide depot stock targets and factory shortage event history, v40/v39 migration host-verified. Outstanding: independent repeat orders, regional stock targets beyond RC35B per-route targets, dispatch priorities, persistent shortage/breach/underpowered alerts, supply throughput and reserves. Retain cargo upgrades, crossings, fluid branching, safe reassignment, recovery, traffic acceptance, exact service telemetry and fleet profiling. No global demand registry or dynamic sourcing is assumed delivered.

RC35D, RC35D.1, RC35E and RC35F first slices delivered; RC35F.1 first slice delivered. RC35B parent was recovered and verified for RC35C. Preserve the exact standalone source archive (SHA256 7f2bdc5ad8a21feea90e425a0e94d4e3642efbfc375052b7dfed2f1c66f059bd), verify it and back up source bytes or a verified delta. Expected ROM SHA256 4ba15349469d3a5b0f1fa39ee6de159eed70a007d7c84251d158885e66cca4bb.

- RC35F.1 — The Operator's Field Journal: Quest Book ([first slice delivered](releases/rc35f1/RELEASE.md); additive). 16 goals in four chapters, actual achievement predicates, once-only rewards, pin and v41/v40 migration; military/frontier/Ascendancy chapters and richer dependency graph remain open. Chapter-based guided goals, progress, achievements, optional once-only rewards, actual completion predicates, save migration, native beginner acceptance. See [detailed scope](docs/roadmaps/QUEST_BOOK.md). Do not replace RC36–38 or outstanding RC35F scope.

### RC36 — Living civilization, exploration and regional progression

- RC36A ([candidate delivered](releases/rc36a/RELEASE.md); native acceptance and binary publication pending): four opt-in licensed civilian workshops, powered local logistics terminals, real stock-consuming dawn batches, route reserve protection, territorial risk, workforce capacity 1–3 batches/day, Civic status interface, Chapter V and v42 migration from original v41 serializer. Clean packed rebuild matched. Independent citizens, bespoke settlement construction/art, richer supply planning and natural balance remain follow-up scope. [Validation](releases/rc36a/validation.json).
- RC36B: environmental diversity, ridge and crossing improvements, discoverable ruins, exclusive regional technology, exploration relics, unique research and guarded sites.
- RC36C: Warden guardian progression with recognizable phases, telegraphs, recovery windows, distinctive art, guarded territory and exclusive rewards; deterministic boss status, exactly-once unlocks, defeat/reset/recovery and no permanent softlocks.
- RC36D: regional operations dashboard with world map, routes, depots, vehicles, trade stations, risk, stocks, demand, throughput, priorities, restoration status and actionable management. 240x160 readability and consistent menu pause. Refine onboarding, economy, controls, camera, contextual sprint and punch responsiveness; keep routine notices outside central play area.

### RC37 and onward — Optimization, balance and release acceptance

- Full inherited regression coverage (including earlier RC25 timeout), clean archive reproducible build, checksum manifest, measure ROM/EWRAM/IWRAM and worst-case frame timing. Current RC33D: 16 MiB ROM, 248620/262144 EWRAM bytes, 13524 free, IWRAM code 18480, BSS 2104; these are baseline manifest values, not future guarantees.
- Native mGBA boot/input/audio, frame-rate/performance, cold flash save/load, original v0.9.0 migration and current-schema migration, redundant/disposable-save interruption/recovery. Human fresh-campaign economy, established-network and multi-night balance, combat fairness, onboarding, exploration and progression. No final v1.0.0 release until critical gates pass.
- Complete artwork integration and collision/readability review; source repository standalone import, durable binary and editable-master backup. Current GitHub release deltas require exact baseline ZIPs.

### RC38 — Ascendancy: Industrialized strategic supremacy (planned expansion)

- RC38A / ASC-01: industrial sovereignty, resilient generation/storage, regional grids, production surplus and reserves.
- RC38B / ASC-02: military-industrial complex, repeat manufacture, regional arsenals, servicing, replacement and readiness.
- RC38C / ASC-03: theater command and sustained remote operations from actual regional bases, concurrent missions, accountable movement and recovery.
- RC38D / ASC-04: integrated defense, standing orders, automated response, repair/rearm and earned deterrence; routine raids become manageable without direct Operator intervention.
- RC38E / ASC-05: cross-region campaign readiness, earned victory/continued sandbox, natural endgame scenario, supply disruption/recovery, save/load and native performance acceptance.

See [full requirements and proposed scenario targets](docs/roadmaps/ASCENDANCY_AND_EXPERIENCE.md). Depends on RC35D/F, RC36 regional command and RC37 profiling; no free resources, teleportation, invulnerability or forced escalation. Existing release acceptance remains independent.

## Parallel art programme

See [live queue](ARTWORK_DEPENDENCIES.md), [3D production roadmap](docs/art/3D_PRERENDERED_STRUCTURE_ROADMAP.md), [ART-S01](docs/art/ART-S01_MANIFEST.md) and per-release addenda. S01 military industry; subsequent military/civilian infrastructure, defenses, vehicles, characters, enemy camps, fluids/pumps and environmental families. Author real 3D masters and pre-render to native GBA sprites, not runtime 3D. Match Operator camera, palette, lighting and anchor; separate footprint from height/occlusion; use real production, power, cargo, damage and repair states. Track approval/export/integration/native acceptance independently. Do not block unrelated feature work.

## Scope crosswalk and release requirements

- RE1 regional industry → RC34A/B, RC36; RE2 custom routes → RC35A/B/F; RE3 courier manufacturing/energy → RC35A/F; RE4 supply defense → RC34C/D, RC35D; RE5 dashboard → RC35F/36D.
- CE1 responsive combat → RC33E/35E/36D; CE2 hostile diversity → RC35E/36C; CE3 equipment → RC35E; CE4 territorial conflict → RC34C/D/35D; CE5 Wardens → RC36C. Existing implementation status must be checked before work; shared requirements are not counted twice.
- Every candidate: native ROM, complete source/assets/tests, cumulative Field Manual, release notes, validation record, relevant inherited tests, clean rebuild, artwork contract updates when dependencies change, GitHub backup and in-chat downloads. Clearly label partial, timed-out and untested gates. Use intermediate release candidates rather than drop requirements. Exact recipes, building dimensions, counts and timings are implementation decisions pending testing.

## Authoritative references

- [Original regional expansion](docs/roadmaps/original/REGIONAL_EXPANSION_ROADMAP.md)
- [Original combat expansion](docs/roadmaps/original/COMBAT_EXPANSION_ROADMAP.md)
- [Integrated post-RC32 roadmap](docs/roadmaps/INTEGRATED_POST_RC32_ROADMAP.md)
- [RC33D release](releases/rc33d/RELEASE.md) and [validation](releases/rc33d/validation.json)
- [Artwork dependencies](ARTWORK_DEPENDENCIES.md)

Next: owner native launch and live-save acceptance of RC36A, plus binary asset publication; then RC36B environmental diversity and exploration. Continue Quest Book alongside regional, military and Ascendancy features, preserve outstanding industrial, logistics, equipment, combined-arms and UX-11–15 scope, RC36–38, parallel cinematic remaster and independent playtesting. Native acceptance remains pending.
