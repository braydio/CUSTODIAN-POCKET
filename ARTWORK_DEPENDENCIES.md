# Artwork dependencies — CUSTODIAN: Outpost

**Canonical cross-thread handoff | Gameplay baseline: RC36B published; RC40C delivered host candidate | Updated 2026-12-11**

This is the live artwork request queue for the gameplay and artwork development threads. Feature development proceeds independently of artwork production; provisional sprites are permitted until approved replacements are integrated. The previous alternating-turn cadence is superseded by the two parallel threads. The detailed art-series specifications remain in force.

RC35B release metadata describes route stock-target controls; no new artwork contract is documented. Existing asset requests and integration statuses are unchanged pending source inspection.

RC35C adds UI-only guidance and diagnostics; no new asset contracts. Existing queue unchanged.

## Cinematic artwork — CIN-001

RC35C.1 introduces a provisional original procedural 240×160 opening cinematic; no existing building/actor requests change. Future authored replacement: matching camera-locked intact and ruined city scenes, established Lattice geometry, separable intact/shattered segments, cloud/transport/ash layers, single whiteout. Editable masters and approved 240×160 indexed exports; native playback not yet accepted. See [The Fracture](releases/rc35c1/RELEASE.md). Preserve existing 108-frame timing or revise deliberately with the gameplay thread.

**Remaster request expanded (2026-12-09):** CIN-001 / RC35C.2 is a parallel authored 3D cinematic workstream. [Shot, export and acceptance specification](docs/roadmaps/ASCENDANCY_AND_EXPERIENCE.md). Commission matching intact/ruined city scene masters, established Lattice geometry and identifiable breakable structures, transit/cloud/ash/debris layers, original soundscape, ~12s native sequence. Keep provisional playback until replacement passes; no changed approval status and no blocker to RC35D. ASC-01–05 potential industrial/strategic asset families are planning-only; register concrete runtime contracts after implementation. UX-11–15 primarily interface, not a new model commission.

RC35D first Combined Arms slice reuses existing Vanguard, Siege and convoy visual families; no new model or footprint contract. Existing art approval statuses unchanged. [Release](releases/rc35d/RELEASE.md). Preserve CIN-001 and future Ascendancy requests.

RC35D.1 clarity pass is UI/read-only diagnostics only; no new model, sprite, port or footprint contracts. [Release](releases/rc35d1/RELEASE.md). Prior artwork requests, CIN-001 and approval statuses unchanged.

RC35E adds Servo Greaves using the existing Operator appearance and an independent ranged target UI bracket. No new model or sprite required to test the equipment effect; distinct wearable greaves and weapon-bearing poses remain future art follow-up, subject to native scale/anchor and pose review. No changes to existing approval statuses, CIN-001 or building contracts. [Release](releases/rc35e/RELEASE.md).

RC35F standing manufacturing and sector stock target reuse current structures and UI; no new model contracts. [Release](releases/rc35f/RELEASE.md). RC35F.1 Quest Book planned UI/achievement icons only as needed; preserve all artwork approvals and cinematic scope.

RC35F.1 Quest Book uses existing UI typography and no new model or sprite contracts. [Release](releases/rc35f1/RELEASE.md). Preserve existing artwork approvals and CIN-001.


RC36C source inspection confirms existing anchored 40×40 Warden, center anchor (20,20), three generated provisional poses, 112 px locked beam lane, radial perimeter, HP and phase overlay. No new actor, palette bank, footprint or production art approval. See [RC36C provisional Warden art contract](docs/art/RC36C_ART_REQUIREMENTS.md). RC36D planned UI-only first slice requires no new art family.


RC38B/C first slices reuse existing assembly plants, service structures, Vanguard/Siege and tactical movement; new Arms/Ops UI only. No new footprint, sprite family, production art approval or animation contract. Preserve existing requests and separate native acceptance. Broader Ascendancy structures remain planned, not asset contracts.


RC38D/E first slices reuse current units, surveillance, defenses and regional command. Reserve response and Asc charter are logic/UI changes; no new sprite family, actor footprint, production art approval or animation contract. Preserve parallel art and outstanding native review.


RC39A/B consolidation and power optimization change logic, telemetry and save proof only. Existing artwork contracts and approvals unchanged; native visual acceptance remains open.


RC39C/D power warnings, service allocation and directed recovery are logic/UI changes, no new artwork contract. Existing approvals unchanged; native visual acceptance open.


RC39E release hardening adds integrated acceptance tests and version identity only; no change to existing production artwork contracts or approvals.


RC40A qualification changes release identity and host tests only; no new artwork contracts or approvals.


RC40C qualification closure changes tests/evidence only; runtime and artwork contracts unchanged. Native visual review remains open.


RC40C protected industrial qualification reuses existing structures and visual assets; no new art contract or approval.


RC40C contested electrical qualification uses existing runtime assets and contracts; no new art requests or visual approvals.

## Active asset requests

| ID | Asset | Introduced | Runtime footprint | Priority | Status | Specification / handoff |
|---|---|---|---|---|---|---|
| S01-001 | Vehicle Assembly Plant | RC32 | 2×2 / 32×32 px | P0 | Requested; integration pending | [ART-S01](docs/art/ART-S01_MANIFEST.md) — camera and scale calibration pilot, idle/working/unpowered/damaged |
| S01-002 | Munitions Warehouse | RC32 | 2×2 / 32×32 px | P1 | Requested; integration pending | [ART-S01](docs/art/ART-S01_MANIFEST.md) — stock overlays and working state |
| S01-003 | Maintenance Workshop | RC32 | 2×2 / 32×32 px | P1 | Requested; integration pending | [ART-S01](docs/art/ART-S01_MANIFEST.md) — servicing and power states |
| S02-001 | Barracks | RC32 | 2×2 / 32×32 px | P2 | Queued | Distinct barracks, Vanguard deployment, idle/working/unpowered/damaged |
| S02-002 | Observation Tower | RC32 | 1×1 / 16×16 px | P2 | Queued | Surveillance array, online/offline, contact indicator; upper layer requires renderer support |
| S02-003 | Bunker | RC32 | 1×1 / 16×16 px | P2 | Queued | Armored emplacement, firing and damaged states; solid, not enterable |
| S02-004 | Industrial Refinery | RC33A | 2×2 / 32×32 px | P1 | Requested; provisional art in game | 4 W; 3 scrap → 2 metal per batch; west input/east output; idle, processing, blocked, unpowered, damaged |
| S02-005 | Heavy Manufacturing Plant | RC33A | 2×2 / 32×32 px | P1 | Requested; provisional art in game | 5 W; 2 scrap + 3 metal → 2 electronics; west input/east output; idle, processing, blocked, unpowered, damaged |
| S02-006 | Regional Warehouse | RC33B | 2×2 / 32×32 px | P1 | Requested; provisional art in game | [RC33B contract](docs/art/RC33B_ART_REQUIREMENTS.md) — kind 53; shared capacity 60; stock/damaged states |
| S02-007 | Industrial Power Station | RC33B | 2×2 / 32×32 px | P1 | Requested; provisional art in game | [RC33B contract](docs/art/RC33B_ART_REQUIREMENTS.md) — kind 54; 12/6/0 W solar generation; operating/offline/damaged |
| S02-008 | Electrical Substation | RC33B | 1×1 / 16×16 px | P1 | Requested; provisional art in game | [RC33B contract](docs/art/RC33B_ART_REQUIREMENTS.md) — kind 55; energized/offline/damaged relay |
| S02-009 | Logistics Terminal | RC33B | 2×2 / 32×32 px | P1 | Requested; provisional art in game | [RC33B contract](docs/art/RC33B_ART_REQUIREMENTS.md) — kind 56; 40 items; 1 W console; stock/power/damage |
| S02-010 | Reinforced Wall | RC33C | 1×1 / 16×16 px | P1 | Requested; provisional art in game | [RC33C contract](docs/art/RC33C_ART_REQUIREMENTS.md) — kind 57 / breach 63; 16 connectivity masks; repairable rubble |
| S02-011 | Heavy Gate | RC33C | 1×1 / 16×16 px | P1 | Requested; provisional art in game | [RC33C contract](docs/art/RC33C_ART_REQUIREMENTS.md) — kinds 58–61; both axes, closed/open, failed-open and repaired; post collision |
| S02-012 | Armored Road | RC33C | 1×1 / 16×16 px | P1 | Requested; provisional art in game | [RC33C contract](docs/art/RC33C_ART_REQUIREMENTS.md) — kind 62; connected paving, sabotage and repair states |
| S03-001 | Directional Fluid Pipe | RC34A | 1×1 / 16×16 px | P1 | Requested; provisional art in game | [RC34A contract](docs/art/RC34A_ART_REQUIREMENTS.md) — kinds 64–67, four directions and connection masks, walkable, water/damage indicators |
| S03-002 | Shoreline Water Pump | RC34A | 1×1 / 16×16 px | P1 | Requested; provisional art in game | [RC34A contract](docs/art/RC34A_ART_REQUIREMENTS.md) — kind 68; west natural intake/east outlet, 2 W, dry/paused/powered/damaged |
| S03-003 | Water Storage Tank | RC34A | 1×1 / 16×16 px | P1 | Requested; provisional art in game | [RC34A contract](docs/art/RC34A_ART_REQUIREMENTS.md) — kind 69; west inlet/east outlet, 32 water, level states |
| S03-004 | Wet Refinery | RC34A | 2×2 / 32×32 px | P1 | Requested; provisional art in game | [RC34A contract](docs/art/RC34A_ART_REQUIREMENTS.md) — kind 70; south-west fluid inlet, west solid input/east solid output, 5 W, operational states |
| S03-005 | Configurable Solid Splitter | RC34B | 1×1 / 16×16 px | P1 | Requested; eight new provisional variants in game | [RC34B contract](docs/art/RC34B_ART_REQUIREMENTS.md) — kinds 29–32; four headings × three output pairs; rear input, walkable |

Artwork-thread progress has not been independently reconciled in this initial queue. Requested/queued does not imply that a model has not already been made in that thread. No asset is marked approved or integrated without evidence.

## RC33D automation addendum

No new model families. Existing assembly plant, barracks, maintenance workshop, refinery, heavy factory and logistics terminal require per-building operation/paused/repair and reserve-policy presentation as applicable. See [RC33D artwork integration addendum](docs/art/RC33D_ART_REQUIREMENTS.md). Preserve other thread progress and existing IDs.

## RC33E Operator and raid animation addendum

No new model families. Existing Operator and hostile animation contracts now use shorter light-combo durations, unchanged contact poses and longer raid structure-strike telegraphs. See [RC33E animation integration addendum](docs/art/RC33E_ART_REQUIREMENTS.md). Preserve all existing asset IDs and artwork-thread progress.

## RC34B artwork integration addendum

Existing machines require a distinct manual-off presentation; stored inventory and actual ports remain visible. Configurable splitter outputs require native-scale directional markings matching the actual routing mode. See [RC34B contract](docs/art/RC34B_ART_REQUIREMENTS.md). Operator distance-driven walk/sprint timing now targets 135/240 px/s. No new model families or change to other thread's approval status.

## RC34C Dominion artwork addendum

Existing stronghold footprint/renderer now distinguishes supply hub and forward camp; optional Sentinel convoy escort uses the existing actor family. See [RC34C integration requirements](docs/art/RC34C_ART_REQUIREMENTS.md). No new actor or construction kind, and no approval status change. The melee reticle and notifications are UI overlays.

## RC34C.1 command interface addendum

UI-only update; no new models or simulation-state contracts. See [RC34C.1 integration notes](docs/art/RC34C1_ART_REQUIREMENTS.md).

## RC34C.2 power-view addendum

No new model families. UI overlays reflect real allocated electrical states and battery charge, with native-scale labels and bars; see [integration notes](docs/art/RC34C2_ART_REQUIREMENTS.md). Preserve existing geometry, art approvals and integration status.

## RC34C.3 consolidation addendum

No new model families or changed simulation contracts. Preserve runtime power state marks and battery flow/charge indicators independently of baked structure art. See [RC34C.3 artwork integration](docs/art/RC34C3_ART_REQUIREMENTS.md).

## RC34D integration

No new model families. Existing military units, camps and territory UI reused; preserve their existing contracts. [Release](releases/rc34d/RELEASE.md).

## RC35A integration

Existing vehicle and depot artwork reused; no new model families or footprint changes. [Release](releases/rc35a/RELEASE.md).

## Upcoming feature dependencies (not yet commissioned)

Upcoming: RC34C/D Dominion infrastructure and territorial counteroffensives; deeper regional commodities and fluid branching remain follow-up scope. Record actual runtime kinds, footprints, ports, collision, animation signals and acceptance constraints when gameplay contracts are implemented. Do not guess final geometry or commission speculative models as if those contracts were frozen.

Later: Dominion camps and escort vehicles; additional military formations and equipment; civilian industry and settlements; pipes, pumps and liquid-processing machinery; environmental objects. See the [integrated roadmap](docs/roadmaps/INTEGRATED_POST_RC32_ROADMAP.md). No earlier gameplay scope is dropped.

## Handoff workflow

1. **Gameplay thread:** Before closing each feature slice, add/update the rows for every new or changed art dependency. Include stable ID, feature/release, actual runtime kind when known, footprint and anchor, collision/ports, visual states and simulation triggers, priority, and link to any detailed contract. Use provisional art if the final asset is not ready. Do not block unrelated gameplay.
2. **Artwork thread:** Read this manifest first. Work against the listed contracts and the [3D structure art roadmap](docs/art/3D_PRERENDERED_STRUCTURE_ROADMAP.md). Record model revisions, editable master/GLB path or durable artifact reference, scene-composer project/camera/lighting settings, capture/export manifest, and review evidence. Update the existing row (or link a detailed series document), rather than make a second competing queue.
3. **Review:** Record review approval separately from technical export readiness. Mark an asset ready for integration only when native-scale output, palette, anchor, masks, states, footprint and provenance are available. A high-resolution render alone is insufficient.
4. **Gameplay integration:** Consume approved exports, preserve collision and port semantics, bind animation to actual simulation state, test placement/rendering/occlusion/save behavior and resource budget. Record integrating commit/release and evidence. Mark native acceptance separately from host verification.
5. **Change control:** Keep IDs stable. If a gameplay contract changes, flag the impacted asset for rework and link the reason. Fetch the latest manifest before writing, preserve the other thread's updates, and resolve overlapping edits rather than overwriting them. Keep completed rows as history.

Status vocabulary: queued → requested → modeling → review → approved → export-ready → integrated (host verified) → native accepted. Rework and blocked can occur at any stage; record reason. Provisional runtime art and model review are separate from integration. P0 = shared calibration or blocking dependency; P1 = current feature/near-term integration; P2 = planned conversion. No automatic changes to gameplay mechanics from art review alone.

## Common technical contract

- Editable 3D masters and reproducible material/render/export settings; custom Scene Composer captures may be used for review.
- Match the actual Operator and square gameplay grid. Native display 240×160, tile 16×16, Operator canvas 52×52 with anchor (26,43), measured idle silhouette 30–33 px tall (RC32 baseline). Camera settings must be calibrated and recorded, not presumed.
- Base exports match existing footprints and palette constraints; taller visual layers need explicit depth/occlusion support. Preserve anchors, transparent background, ports and collision. Animation follows the simulation.
- Use the detailed [ART-S01 manifest](docs/art/ART-S01_MANIFEST.md) for asset specifications and measured acceptance gates. Retain editable masters and generated exports in GitHub or a durable linked store; never treat a chat-only preview as the master.
- Full source checkout and binary backup are still incomplete; current release records are delta-based. Native mGBA acceptance remains pending.

## RC36A / RC36B frontier additions

RC36A reuses four existing commercial relic tiles with runtime population dots; no new independent civilian actor or structure family. RC36B adds four provisional non-blocking frontier ruin markers, recovered/guarded visual states, sparse regional ground detail, and existing stair/bridge wayfinding. [Concrete RC36B art contracts](docs/art/RC36B_ART_REQUIREMENTS.md). Host captures only; editable masters and native review pending. Preserve prior approval and production statuses.

## Reference links

- [Latest gameplay slice — RC34C.2](releases/rc34c2/RELEASE.md)
- [RC34C.1 gameplay slice](releases/rc34c1/RELEASE.md)
- [RC34C gameplay slice](releases/rc34c/RELEASE.md)
- [RC34C Dominion artwork requirements](docs/art/RC34C_ART_REQUIREMENTS.md)
- [RC34B gameplay slice](releases/rc34b/RELEASE.md)
- [RC34B artwork integration requirements](docs/art/RC34B_ART_REQUIREMENTS.md)
- [RC34A gameplay slice](releases/rc34a/RELEASE.md)
- [RC34A detailed fluid infrastructure requirements](docs/art/RC34A_ART_REQUIREMENTS.md)
- [RC33E gameplay slice](releases/rc33e/RELEASE.md)
- [RC33D gameplay slice](releases/rc33d/RELEASE.md)
- [RC33C gameplay slice](releases/rc33c/RELEASE.md)
- [RC33C detailed fortification artwork requirements](docs/art/RC33C_ART_REQUIREMENTS.md)
- [RC33B detailed infrastructure artwork requirements](docs/art/RC33B_ART_REQUIREMENTS.md)
- [ART-S01 — measured asset manifest](docs/art/ART-S01_MANIFEST.md)
- [3D artwork production roadmap](docs/art/3D_PRERENDERED_STRUCTURE_ROADMAP.md)
- [Integrated gameplay roadmap](docs/roadmaps/INTEGRATED_POST_RC32_ROADMAP.md)

## RC40F stone quarry (IND-STONE-01)

Runtime contract: building kind71, one 16x16 ground tile, normal structure collision and occlusion, HP8. Provisional indexed idle/operating sprite states, surveyed source corner markers distinct from finite manual deposits, power accent, output capacity bar, inspection and disabled/manual-off/repair state cues. No conveyor ports or automatic stone transport in this slice; player collects at reachable adjacent side. Preserve actual footprint/anchor, readability at 240x160 and terrain eligibility markers. Future editable 3D master, matched camera/lighting and native visual review remain planned; no art approval or native acceptance implied. See [RC40F release](releases/rc40f/README.md).

## RC40G stone cargo visual contract

Existing quarry art remains provisional; adjacent belt unloading uses distinct stone cargo (ID5), neutral rock-pile belt marker, stone convoy marker and existing stone inventory icon in shared depot status, route editor and interaction HUD. Host frames in [RC40G release](releases/rc40g/README.md); no new external master or approval, native readability pending. Preserve resource identities, 16x16 quarry anchor and cardinal outlet semantics; no crusher or dedicated new structure in this slice.

## RC40H Operator Aerial Evade V4

Owner source render ZIP preserved intact in complete RC40H source; eight directions, 27 body-only frames at24 FPS, 52x52 indexed packed sprites, fixed (26,43) anchor. Existing Operator palette and occlusion path; visual retime to existing dodge cooldown, no source animation edits. [Release and host captures](releases/rc40h/README.md). Native motion/visual approval pending. ANIM-VFX-01 is separate planned effect atlas/event/attachment contract; no baked particles in body frames and no approval of future effect assets implied.
