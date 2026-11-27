# CUSTODIAN: Outpost — Cumulative Field Manual

**Edition RC29 | Strategic Warfare & Living Frontlines** · Living player reference. This manual describes the currently implemented game, not the future roadmap. Earlier milestone guides are retained as historical release notes; use this edition for current controls. Native mGBA acceptance is still pending.

## 1. Getting started

Launch the `.gba` in mGBA at normal speed. Select New Game and confirm. You begin with 8 scrap and 8 stone at (31,96). Explore the paths, face resource deposits and tap A to harvest. Keep spare scrap for repairs. Build a solar array, extractor and storage, then connect production via conveyors and establish a turret and battery. Explore relic sites to supplement manufacturing and research. Avoid assuming the first night is forgiving: batteries need time to charge, and enemy raids depend on observed installations and their available reinforcements.

## 2. Controls

| GBA input | Action in world |
|---|---|
| D-pad | Walk/facing (eight directions) |
| A tap/release | Interact, collect, salvage, operate gate |
| A held with movement | Sprint; release after sprint does not interact |
| B tap | Light attack; repeated taps buffer four-stage combo |
| Hold opening B | Convert initial jab to heavy attack (if enough stamina) |
| L + direction | Dodge; release L before next dodge |
| L held + tap B | Fire equipped sidearm or rifle; from neutral avoids accidental dodge |
| L tap/release | Quick utilities |
| R | Facing-target contextual actions |
| Select | Construction catalogue |
| Start | Pause |

Catalogue: L/R categories, D-pad choose item, A select; in placement D-pad moves cursor, A builds (hold A + D-pad to paint foundations, roads or bridges), B returns to catalogue, Select exits. The Removal category requires two deliberate A presses. B returns from most menus. In context, choose actions with up/down, A confirms: inspect, collect/use, repair, insert, recover input, manual raid (turrets), exchange fragments (terminal), as applicable. Menus freeze simulation except active placement gameplay. Routine notices are in the bottom HUD strip.

## 3. Build, materials and production

Construction catalogue shows material costs and requirements. Foundations, roads, bridges and walls, gates, conduits, four directional conveyors, splitters/mergers, solar arrays, extractors, storage, two fabricators, turrets, batteries, lamps, research and advanced structures are available. Solar arrays, extractors, storage and fabricators occupy 2×2 tiles. Other ordinary structures occupy 1×1. Elevation crossings require stairs/ramps; raised construction requires the designated flat area. Closed gates and solid structure footprints block movement. Open gates have physical posts; enter down the center opening. Do not attempt placement where your feet overlap a solid footprint. Some inventory-bearing or assigned structures cannot be removed until cleared or their routes are disabled and idle.

### Prepared surfaces (RC21.2–RC24)
Select > Structures > Foundation or Road. Both cost 1 stone per tile and automatically connect to cardinal neighbors at the same elevation. Foundation is full-width industrial flooring; road is a narrower marked transport lane with corners, end caps, T-junctions and crosses. Foundations and roads are optional and can be built over one another or removed with the confirmed Removal tool (no material refund). Ordinary buildings can be placed over either surface; demolition leaves a foundation. Neither surface changes elevation, removes obstacles or provides structural armor.

Operator movement (pixels per 30 Hz simulation step, cardinal): natural 4 walk / 8 sprint; foundation 5 / 9; road 5 / 10. Dodge is unchanged. Couriers entering a road tile reduce the configured step delay by 2 ticks, minimum 1; charge consumption per tile is unchanged. Regional and custom couriers benefit. RC24 plans civilian routes by estimated travel ticks; longer paved detours can win. Battery-constrained vehicles may fall back to the shortest feasible path. Existing in-flight routes are retained until normal replanning or return; new dispatches use the new planner. Roads do not alter threat avoidance, collision, power or cargo accounting. Connect roads to depot perimeters, checkpoints and service stations. Roads themselves need no power.


| Production | Inputs / behavior |
|---|---|
| Extractor | Produces scrap when powered; 100 simulation ticks per unit; 4-unit output buffer |
| Metal fabricator | 2 scrap → 1 refined metal |
| Parts fabricator | 1 scrap + 2 metal → 1 electronics; Archive upgrade reduces metal to 1 |
| Storage | Shared capacity 20 units across transported scrap/metal/electronics |
| Conveyor | Directional, physically moves cargo; use junctions to split or merge |

Fabricators use west input and east output. R > Insert materials and Recover inputs permit manual handling. A on a facing machine collects/uses it where applicable. Connect the actual output to a receiving belt or buffer. Inspect with R > Inspect to see power, input, output, progress and damage. Disabled machines preserve inventories. The command console estimates production readiness rather than measuring historical throughput.

## 4. Power and survival

A 270-second day/night cycle: day 120 s, dusk 30 s, night 90 s, dawn 30 s. Solar array output is 4/2/0/2 power units respectively. Extractor consumes 2, fabricator 3, standard turret 3, lamp 1, research 2, heavy turret 5. Batteries store surplus, then supply connected consumers when generation is insufficient. Standard capacity 360 watt-seconds, rate 4; advanced 720 and 8. Grid connectivity and available throughput matter as much as total stored energy. Turrets receive nighttime priority during shortage. Lamps consume power during daylight too. Repair a damaged structure via R > Repair for 1 scrap (2 integrity normally, 4 with Reclamation license, +1 with Warden Core). Destroyed walls/gates/turrets require rebuilding.

## 5. Research and exploration

Start > Expedition: map shows terrain, Operator, sites, infrastructure and couriers. D-pad pans, A zooms, L centers on Operator, R cycles sites, Select opens Territory. Face a site and tap A for one-time rewards. Fragments can substitute for electronics in research; after both tiers, trade spare fragments at a powered terminal with the contextual action.

| Site | Coordinates | Initial rewards |
|---|---|---|
| Scrap Field Cache | 24,59 | 4 scrap, 2 metal, 1 fragment |
| Ridge Signal Relay | 33,11 | 2 metal, 1 electronics, 1 fragment |
| Relic Archive | 97,23 | 3 metal, 2 electronics, 1 fragment |
| Drainage Pump | 100,86 | 3 scrap, 1 metal, 1 electronics, 1 fragment |

Build a powered Research Terminal. First tier (2 metal + 1 electronics, 3 seconds) unlocks advanced batteries; second (3 metal + 2 electronics, 5 seconds) unlocks heavy turrets. Research pauses on power loss. See Technology page for current tier.

## 6. Combat and equipment

100 stamina; each light stage costs 8, heavy opening strike 30, dodge 24. Dodge travels up to 32 px in four simulation ticks, with active-dodge invulnerability and 16-tick cooldown. Stamina regenerates after a short recovery delay. Melee uses directional reach, contact poses, poise, stagger and hit-stop. Heavy attacks are especially useful against armored enemies. Death returns the Operator to deployment without erasing industry/inventory. B combos, heavy and dodge retain the existing animation library; dedicated weapon-bearing animations are not yet included.

| Enemy | Role | Salvage from Operator kills |
|---|---|---|
| Sentinel | Direct melee | Actuator |
| Stalker | Quick lunge/retreat | Servo assembly |
| Bastion | Armored assault, structure damage | Armor plating |
| Watcher | Reconnaissance and alerts | Sensor array |
| Lancer | Telegraphs ranged shots; use cover/dodge | Energy emitter |

Face an operational powered Research Terminal; Start > Inventory > Select opens Armory. Up/down selects, A crafts or equips. Turret and escort kills do not award Operator salvage.

| Equipment | Cost | Effect |
|---|---|---|
| Servo gauntlet | 3 metal, 2 electronics, 1 actuator | +1 melee damage |
| Bastion plating | 4 metal, 1 electronics, 1 plating | Incoming damage −2, minimum 1 |
| Energy sidearm | 4 metal, 2 electronics, 1 emitter | 2 damage, 96 px range, 1 cell/shot, 400 ms minimum interval |
| Energy rifle | Own sidearm; 6 metal, 3 electronics, 1 emitter, 1 sensor | 4 damage, 128 px range, 2 cells/shot, 600 ms minimum interval |
| Energy cells ×6 | 2 scrap, 1 electronics | Capacity 60 cells |

Only one ranged weapon equipped and one player projectile active; travel time can increase effective firing interval. Cover/elevation block shots. Armory gear bonuses persist.

## 7. Regional industries

Discover a station, build a storage depot, insert supplies (R > Insert) or feed through belts. Start > Courier routes: up/down region, L/R depot, A toggle dispatch. Each station has a charter courier (no manufactured vehicle needed), finite demand of 12 contracts, restoration after three deliveries, and one specialist good per completed return starting at delivery three. Return must unload ordinary cargo before specialist credit. Disable lets a shipment finish; keep room in depot.

| Site | Outbound | Normal/restored return | Specialist license (2 goods) |
|---|---|---|---|
| Scrap Field | 2 metal | 5/6 scrap | Recovered alloy: 4 integrity per scrap |
| Ridge | 1 electronics | 3/4 metal | Precision parts: fabrication 3 s instead of 4 |
| Archive | 2 electronics | 5/6 metal | Archive cipher: electronics uses 1 metal instead of 2 |
| Drainage | 4 scrap | 2/3 metal | Coolant: extraction 80 vs 100 ticks |

Select once from trade opens Regional industries; choose region, A commissions. Licenses are global permanent upgrades, not independent player-built regional factories. Specialist goods have their own ledger. Contracts do not regenerate.

## 8. Custom supply network and fleet

Start > Courier routes > Select twice: Supply network. L/R route slot (two available); up/down field; left/right edit source, destination, material (scrap/metal/electronics), batch 1–20, reserve 0–19, priority. A enables dispatch; A on Recall returns uncommitted cargo to source. Stop and wait until idle before changing endpoints. Higher priority routes dispatch first; shared reserve protects enabled-route stock. Full/disabled destination waits, retaining cargo. The optional East depot output sends chosen material to a connected conveyor, respecting route reserves. Storage can still be collected manually.

Select again: Fleet. L/R vehicle slot, up/down action, A execute. New custom routes require manufactured vehicles. Pre-v10 saved custom routes may retain charter transport. Build at an assigned source depot with stopped/idle route. Light costs 3 scrap/3 metal/1 electronics, carries 6, charge 2048, 4 ticks/tile. Heavy costs 3 scrap/5 metal/2 electronics, carries 20, charge 4096, 8 ticks/tile. Source depot must have accessible surplus solar power; vehicle charging follows ordinary grid and stationary battery allocations. No free power; dispatch needs round-trip charge. New vehicles start empty. One charge per tile; reroutes can cost more. Replace light with heavy at full cost; vehicle-specific modules reset.

| Fleet action | Cost / effect |
|---|---|
| Dock charger | 2 scrap, 2 metal, 1 electronics; doubles maximum charge throughput |
| Battery module | 3 metal, 2 electronics; +50% charge capacity |
| Servo module | 2 metal, 1 electronics, 1 Stalker servo; faster travel |
| Heavy armor retrofit | 3 metal, 1 electronics, 1 Bastion plating; HP 10→14, damage −1 |
| Build escort | 3 metal, 2 electronics, 1 actuator; attached drone, 48 px range, 1 damage/shot, costs 2 charge |
| Emergency charge | 2 scrap, 1 metal; recover stranded vehicle without teleport |
| Repair nearby | 1 scrap restores up to 3 integrity; same elevation within 48 Manhattan pixels |

Light integrity 6, heavy 10, armored 14. Hostile Sentinel/Stalker/Bastion patrols intercept managed couriers; disabled vehicles preserve cargo. Map marks disabled vehicles. Fastest routes ignore threat; Avoid threat excludes intermediate Dominion sectors and threat ≥60. Endpoints/current sector exempt; no safe path means wait. Escort is attached, not an independent actor. Charter vehicles are exempt from initial combat interception. Field stations can repair/charge nearby vehicles but cannot plan detours.

## 9. Territorial warfare

Start > Expedition > Select: Territory; D-pad sector, L center, R field upgrades. The 4×4 sector grid tracks influence, threat, observed intelligence, reserves, failed assaults and military relays. Industry, powered turrets and beacons build control; enemy presence and relays oppose it. Neutral/abandoned territory drifts toward neutral. Watchers/patrols observe installations using line of sight; remembered targets expire (~180 s). Enemy command chooses known targets by value, observed defenses, recency and history. Nighttime raids spend finite reserves; mixed squads may withdraw after casualties. Hostile sectors support local reserve production, replacement scouts and relays. Counteroffensives favor reclaimed known targets.

Face an eligible building, open Territory > R, A installs retrofit. Eight shared slots:

| Upgrade | Host | Cost | Effect |
|---|---|---|---|
| Command beacon | Lamp | 2 scrap, 2 metal, 2 electronics | +6 influence when powered |
| Defensive checkpoint | Turret | 2 scrap, 4 metal, 1 electronics | +24 px range and +2 influence |
| Field service station | Storage | 2 scrap, 2 metal, 1 electronics | Nearby charging and stock-funded repair |

A military relay has 12 HP, persistent hostile influence and supply production. Attack with melee or L+B. Destroying it removes local reserves, shifts influence +32 toward CUSTODIAN and prevents immediate reconstruction (90 s cooldown). Consolidate with powered infrastructure. The relay core is physically solid in RC21.1; its upper structure is overhead art. Couriers and ground enemy route planning avoid its cell. The Warden is an anchored guardian that protects the relay until defeated, with 32 HP. Armored damage reduction 1 except exposed recovery. Above half HP: pulse radius 40, windup 0.8 s, damage 16; at/below half: radius 56, windup ~0.47 s, damage 24. Attack range is a per-axis square, not circular. Dodge, retreat or use cover. Defeat once for Warden Core (+1 manual repair integrity per scrap); then destroy relay. Boss location emerges dynamically, not guaranteed fixed.

## 10. Regional Command

Start > Regional command. Select cycles Map/Works/Fleet/War/Sites; D-pad selects sector, L centers, R advances; A opens detail/management, B returns. Map: ownership, couriers, infrastructure and relays. Works: depot stock, local power, potential output/input and bottlenecks. Fleet: cargo, delivery totals, integrity/charge, dispatch blockers. War: defenses, reserves, active relay/guardian and retaliatory risk. Sites: contracts, restoration and specialist stock. No remote construction; Works retrofit shortcut still requires facing host. Production rates are estimates, not logged throughput.

## 11. Saves, audio and acceptance

Start > Save world; wait for success before closing mGBA normally. Continue from title loads newest valid checkpoint. Flash 128K (131072 bytes), two alternating banks, CRC and commit marker. RC29 writes save schema v25 and reads prior versions; copy an existing `.sav` to the new ROM basename with mGBA closed and keep a backup. New Game does not immediately overwrite the previous checkpoint until explicitly saved. Audio settings in pause allow independent effects/ambience 0–4. Menu navigation freezes simulation; audio is quieted during pause. No native mGBA boot, sound, FPS or flash acceptance established here. Test at 1× speed, cold save/load (not emulator save states), safe migration/corruption on disposable copies, actual collision, combat and factory performance. Target approximately 100% emulator speed and 270 s cycle ±5%; prior frame rate and human balance gates remain pending.

## 12. Current boundaries and next milestone

Static cliff/water/ruin/deposit grid remains conservative; not every old scenery footprint is individually pixel-authored. Gate posts and 59 explicitly authored new grove trunks use finer ground collision for the Operator, while tile routes remain conservative. Some tall art is foreground/overhead; visual silhouettes are not whole-body colliders. New strongholds have ground collision, not 40-pixel solid boxes. Construction retains whole-tile footprints. Expanded fortresses, renewable contracts, dedicated military factories, standalone field stations and authored weapon-bearing Operator animations remain future scope. Next proposed milestone: industrial warfare, including material-fed military manufacturing, ammunition supply, and forward installations. Reinforced structural foundations and global military navigation remain future work. For release-specific changes and tests see the accompanying collision audit and prior milestone notes in source.


## 13. Military manufacturing (RC22)

Complete both research tiers. Face an operational powered Research Terminal and open **Start > Regional command > Select three times (War) > A**. Choose Install works (3 scrap, 3 refined metal, 2 electronics). One research-terminal retrofit is supported. It uses the terminal's existing 2 W allocation; no separate building or power generator is created.

| Unit | Scrap | Metal | Electronics | Salvage | HP | Attack |
|---|---:|---:|---:|---|---:|---|
| Vanguard | 3 | 4 | 2 | 1 Sentinel actuator | 8 | 1 damage / 18 ticks |
| Siege Carrier | 4 | 6 | 3 | 1 Bastion plate | 14 | 2 vs units / 3 vs relay, 30 ticks |

Choose a unit and press A while facing the assembly terminal. A single funded job occupies the queue for 150 simulation ticks (5 s) and waits for an unobstructed adjacent deployment cell. Power loss or damage pauses assembly without consuming more materials. Resume gameplay for progress; menus freeze time. Up to three active military units can be maintained. A funded job prevents demolition of the terminal.

Units deploy with 1,200 abstract charge units, use one per pixel moved and four per attack. They defend their deployment area, engaging nearby visible hostile forces. Siege Carriers also seek nearby military relays, including Warden-guarded relays. Warden pulses can damage military units. Travel is faster on roads; local pathfinding respects terrain, gates and ground obstacles. Units return for charging at low charge and resume after fully recharged, provided the assembly remains powered and accessible. A single nearby unit is serviced per tick in rotation when the assembly queue is idle.

The three unit rows display integrity (cyan) and charge (gold). Stand within 24 pixels of a unit with clear sight and select its row, then A: one scrap repairs up to three HP; a fully depleted unit instead receives 240 charge for two scrap and one metal. Destroyed units must be manufactured again. No salvage is awarded to the player for automatic unit kills. Friendly markers appear cyan on the Regional Command Map; deployment and loss messages remain in the bottom HUD.

RC23 extends the original automatic behavior with manual orders (chapter 14). No dedicated reconnaissance drone, separate military factory or independent service building yet. Optional military ammunition logistics is described in chapter 16. Unit sprites use eight directional views and two motion poses per class. Local routing is conservative at elevation changes and does not guarantee navigation around large barriers. The v22 save retains assembly progress, units, positions, charge, HP, return state and tactical assignments. Back up prior saves. Native mGBA acceptance remains pending.


## 14. Tactical command (RC23)

Open Start > Regional command > War (Select three times from Map) > A (Military assembly) > Select (Tactical command). D-pad moves the target tile; L/R cycles individual slots and All units. Hold R while pressing a direction for four-tile cursor increments (initial R press also changes selection). Select cycles the proposed order. A issues it. B returns to assembly; B again returns to pause. Resume gameplay for units to act. The panel shows the actual assigned order of each active unit, integrity and charge, and the number of currently observed enemies. Cyan markers are friendly units, gold markers indicate eligible service retrofits and assigned targets, red markers indicate known relays and currently observed enemies, and the pale marker is the Operator. No new notification interrupts play.

| Order | Behavior |
|---|---|
| Autonomous | Original local defense and siege behavior around launch point. |
| Defend | Move to target and fight visible threats within the assigned area. |
| Patrol | Repeatedly move between current position at assignment and designated tile, engaging nearby visible threats. |
| Attack | Move toward target, engage visible hostiles; Siege Carrier can attack a nearby relay. |
| Escort route 1 / 2 | Follow the respective custom logistics courier, or wait near its source when idle. If unconfigured, return toward deployment area. Engage visible nearby threats. |
| Recall | Go to nearest eligible same-level assembly or installed, undamaged service depot; stay until reassigned. |
| Recon | Move to target and expand current line-of-sight detection from 96 to 144 pixels, without proactively chasing or firing at enemies. |
| Reserve | Stage at target without proactively chasing or firing. |

All units assigns distinct valid nearby destinations for location orders, within two tiles of the cursor. If insufficient legal positions exist the entire group assignment is refused. Empty individual slots and invalid blocked destinations are refused; Attack may target a blocked hostile relay. Units keep existing collision and attack costs. Manual orders, destinations and patrol leg survive flash saves. RC22 v19 units load as Autonomous. Reissuing an order sets a new patrol origin. Group destination spacing and first-step friendly avoidance are not continuous heading-based formations. The existing three-unit cap remains.

**Roads:** manually ordered units use bounded weighted navigation in a 15x15 tile local window, favoring faster road surfaces over an equivalent or sufficiently short natural detour. Autonomous orders retain the prior routing. Larger obstacles can defeat local planning, and routes do not yet traverse elevation changes. Civilian couriers now use the RC24 travel-time-weighted planner (chapter 15). Roads still cost one stone and have no new construction restrictions. Bridges provide the same movement benefits.

**Forward servicing:** use an existing depot (storage) with Service station retrofit. Face it within three tiles; open Start > Regional command > Works > A > A to install the retrofit (2 scrap, 2 metal, 1 electronics; same RC18 field upgrade). Military units on its cardinal perimeter can receive 6 abstract charge per simulation step per 1 W of remaining solar budget, after existing consumers, batteries and courier allocations; no charge is granted during topology refresh or from an offline/disabled depot. Existing assembly charging is unchanged. Recall or low-charge return chooses the nearest eligible same-level service location by Manhattan distance; unpowered locations can require waiting, and approximate reserve estimates do not guarantee sufficient charge around obstacles. Units may be stranded and need RC22 field boosts. Manual units use a distance-aware reserve (minimum 160, estimated direct travel distance plus 48, capped at 1199); low-charge return overrides orders until fully charged, then resumes the assignment. No automatic HP repairs or extra field service building were added. Repair with the existing assembly unit rows and local field repair interaction.

**Reconnaissance:** live contacts only, shared from all active friendly military units. Cover blocks detection. This is a reconnaissance order, not a new dedicated drone, fog-of-war system, or persistent intelligence history. Existing hostile military behavior remains, including attacks on friendly units; no new strategic counteroffensive AI is claimed.

### Local RC23 acceptance

Use mGBA at 1x speed and a disposable copy of any prior save. Complete both research tiers, build a powered Research Terminal, install military works and manufacture a Vanguard and Siege Carrier. Open Tactical command, issue a patrol and attack order, observe distinct destinations and round-trip patrol, then test an escort on an active route. Build a powered service retrofit on a depot, issue Recall, verify charge gain during surplus daylight power and no gain when disabled or without surplus. Set a Recon target and verify contacts disappear behind cover. Save during patrol, close mGBA normally and cold-load the new ROM; confirm order, destination and patrol leg continue. Test migration by copying an RC22 .sav to the new basename while mGBA is closed; older units should load with Autonomous orders. Retain original saves. Check audio, full-screen UI readability, approximately 100% emulator speed and day/night cycle timing. These native and human-balance checks remain outstanding.


## 15. Transportation infrastructure (RC24)

| Surface | Materials per tile | Placement | Effect |
|---|---|---|---|
| Foundation | 1 stone | Ordinary buildable land | Connected industrial flooring; 5 walk / 9 sprint |
| Road | 1 stone | Ordinary buildable land | Fast lane; 5 walk / 10 sprint; faster vehicle movement |
| Bridge | 1 scrap + 2 stone | Empty, same-level lowland water only | Crossable full-width deck; same speed benefit as roads |

**Rapid construction:** Select > Structures. Choose Foundation, Road, or Bridge; release A after selecting the item. Press A to place the first tile, then keep A held and move the D-pad to place subsequent cardinal tiles. Each successful tile consumes its own cost. Already completed tiles are skipped without charge. Invalid terrain, occupied solid buildings and insufficient resources are not overridden. Construction remains within six tiles of the Operator; leave placement and move closer to continue longer corridors. Holding A while moving in placement is not demolition. Use the existing Removal catalogue tool with two deliberate A presses.

**Bridges:** construct contiguous deck segments over water (terrain 8). Start from the bank, extend to another bank, and connect roads at both ends. Bridge tiles do not change the underlying water or elevation. They cannot be used to bridge cliffs, rocks, deposits or higher ground, and ordinary buildings cannot be placed on them. Operator, civilian couriers and military units can cross; hostile units can use the crossing too. Removal refuses a tile occupied by the Operator, friendly military, an enemy or an active courier. Removing an unoccupied segment restores the blocked water. Do not remove a segment that would isolate units on another part of the deck. Bridges are not destructible combat targets in this release. Road/bridge art automatically connects to cardinal neighbors, with a distinct metal deck and route markings.

**Civilian routing:** regional contract couriers and both custom supply routes use a reverse weighted search over the real tile grid. Entering a tile costs one movement tick plus its vehicle delay (road/bridge delay reduction of two, minimum one). Threat avoidance, gate direction, stairs and obstacles remain respected. Battery-powered vehicles prefer a shorter path if the weighted path fails the available-charge check; dispatch retains the original conservative round-trip charge requirement. The maximum saved route is 1,024 steps; an existing shortest-path planner is retained as a fallback. New trips and blocked-route replanning use the new search. Existing paths are not proactively rewritten every time a road tile is added. Travel-time weights exclude traffic waits, combat, service and destination unloading delays; no guarantee of exact arrival time.

**Convoy headway:** on a paved tile, a following courier waits briefly if the next tile contains an active mobile courier travelling in the same direction. Waiting consumes no vehicle charge. Opposing traffic can pass in the abstract two-way lane, and stationary/disabled vehicles do not reserve a lane. This is not a fully physical collision or intersection-reservation system. Existing escort orders, checkpoint coverage and service retrofit mechanics remain available to protect and sustain traffic.

### Local RC24 acceptance

1. Back up the RC23 `.sav`; copy it to the RC24 ROM basename while mGBA is closed. Load Continue and verify tactical orders, cargo, factory state and resources.
2. Open Structures, select Road, release A, then hold A while moving the cursor. Verify one stone per tile, no duplicates, no diagonal gaps, and no construction beyond reach. Try painting through a wall and with zero stone.
3. At the eastern river, test a crossing near world tile y=74 (water x=101–105). Build five bridge segments from x=100, connect road approaches and walk across. Verify occupied removal fails, and removal of an unoccupied tile restores water collision. Rebuild before sending traffic.
4. Send a cargo vehicle between depots on opposite banks; confirm it prefers a viable paved crossing, unloads the correct quantity, and returns. Verify safe route selection and battery-constrained fallback. Send military units across the bridge with a Reserve or Patrol order.
5. Save with a bridge and moving cargo, close mGBA, and cold-load; verify routes, bridge tile geometry, materials and orders. Test normal-speed performance during long route planning, busy factories, convoy traffic, and audio. Native performance and flash acceptance still pending.


## 16. Industrial warfare — supply and service (RC25)

Face your powered military assembly Research Terminal. Open Start > Regional Command > War > A. Press R to install the permanent supply retrofit (4 scrap, 4 refined metal, 2 electronics). This is optional; legacy combat remains unchanged until installed. Existing and newly manufactured units receive 12 rounds. Once installed, every military shot consumes one round plus the existing charge cost. Empty units initiate a servicing return; they cannot fire without ammunition. The ammunition gauge appears below the charge gauge; an empty-ammo indicator appears on the unit.

At headquarters, face the powered assembly and press R to refill six rounds on the first eligible unit within 24 pixels, using 2 carried scrap and 1 electronics. Units must have space for all six rounds. At an existing powered service-depot retrofit, nearby military units automatically receive six rounds per 2 stored scrap + 1 stored electronics, or repair up to 3 HP for 1 stored scrap. These transactions occur on 30-tick boundaries, use available surplus grid power, preserve outgoing route reserves, and prioritize ammunition before repairs. Charge servicing remains available. Units with depleted ammo resume orders once recharged and supplied with at least six rounds. Select Recall to bring damaged units to service; automatic damage-only recall is not implemented.

Configure existing custom supply routes to transport scrap and electronics to the depot (or insert materials manually); no new cargo type is introduced. Two resource crates on the service-depot overlay indicate raw/electronic availability, not power status. Keep the depot powered, clear and supplied. The logistics retrofit and per-unit ammunition persist in v22 saves. v21 and older saves default to legacy combat.

Native acceptance remains pending. Test an actual courier shipment, ammo expenditure, recall/reload, power failure, repairs, cold save/load and v21 migration using a disposable save. Separate factories, physical ammunition cargo, destructible roads and new enemy interdiction logic are future scope.


## 17. Visibility and military industry (RC26)

RC26 extends the RC25 service-depot layer into a compact frontline industry loop. First install the permanent military supply retrofit at the powered assembly terminal exactly as in RC25 (Start > Regional Command > War > A, then R at the terminal). Then build or face an existing **Service station** field retrofit on a storage depot. With the Operator within three tiles of that depot, open **Start > Regional Command > Works** and press **R** to commission **Munitions Works** on that service depot (2 scrap, 3 refined metal, 2 electronics). Each service depot can either remain a plain service point or become a visible munitions-production site with its own stored crate count.

A commissioned works depot converts locally stored **1 scrap + 1 refined metal + 1 electronics** into **one ammunition crate** (up to 4 crates) on 30-tick service boundaries when surplus power is available. Crates are abstract internal stock, not a new convoy cargo type. Nearby military units at the depot perimeter now draw ammunition from stored crates before falling back to direct RC25 raw/electronics consumption. Existing auto-repair and charge servicing still apply. This creates a simple but visible loop: ship inputs to the depot, power it, let it manufacture reserve ammunition, then sustain nearby units from stock.

### Visibility upgrades

- **World overlay:** service depots with commissioned works display an added top marker and visible reserve-crate cues.
- **Tactical command:** service depots with works draw with a larger cyan marker. Tactical command now summarizes **Works** and total **Crates** in the side panel. Units with low ammo or low charge are flagged more clearly.
- **Regional command:** the map and works panels now expose war-work counts and sector munitions stock so the frontier’s military readiness is readable without walking depot to depot.

### Local RC26 acceptance

1. Start from an RC25 or RC26 disposable save with military logistics already available, or install the RC25 military supply retrofit first.
2. Build a storage depot, install the **Service station** retrofit, place nearby power, and commission **Munitions Works** from the Works page with **R** while facing the depot.
3. Insert or route scrap, refined metal and electronics into the depot. At a 30-tick service boundary, verify the works depot converts those inputs into stored ammunition crates (up to four).
4. Move a military unit to the depot perimeter with low or empty ammo. Confirm it reloads from stored crates before consuming fresh raw/electronics inputs.
5. Open Tactical command and confirm service depots with works are visually distinct and that the panel reports **Works** and **Crates**. Check unit low-ammo / low-power readability.
6. Save, close normally, and cold-load. Verify commissioned works, stored crates and military ammo persist. Test migration from an RC25 `.sav` copy while mGBA is closed; pre-existing saves should load with zero commissioned works until you add them.

Native performance, boot, audio and human-balance acceptance remain pending.


RC27 — Physical Ammo Convoys
- Supply Network routes can now switch Material to Ammo crates. These routes only operate between service depots that have commissioned war works.
- War works crates are now physically transported by fleet vehicles instead of being treated as invisible global ammo. Front-line depots must receive crates before nearby units can draw on them.
- Convoys now show visible cargo in the world, and munitions depots show stacked crate stock at the structure itself for quick battlefield readability.
- Ammo-crate route quantities cap at 4, matching war-works storage. Reserve lets you keep some crates at the source depot before dispatching the next convoy.


# RC28 — Convoy interdiction and tactical readability
Loaded ammo couriers are preferential targets for local Sentinel, Stalker and Bastion patrols within 112 pixels (ordinary couriers: 64), subject to line of sight, same elevation and existing combat priorities. Disabled vehicles preserve cargo and can be repaired nearby using existing fleet repair (1 scrap, up to 3 HP). No cargo theft or new strategic raiding AI. Source ammo reserves now apply to unit resupply; stocked works cannot be demolished. Tactical map shows loaded ammo carriers in gold, disabled in warning color; compact labels reduce overlap. Fleet tab distinguishes ammo cargo. Save format remains v24. Native mGBA and full inherited suite pending.


## RC29 — Strategic Warfare & Living Frontlines

Loaded ammunition couriers can be sighted by a living, unstunned Watcher within 128 pixels and clear line of sight. The last observed location is remembered for 900 simulation ticks (30 seconds); a six-second preparation window begins with a new report. A viable Dominion stronghold within 24 tiles on the same elevation can commit two reserves and two local supplies to deploy a Stalker and Sentinel from nearby clear tiles. One party can be active, using existing actor slots 6–7; no deployment during an active ordinary raid or if the slots are occupied. The units approach the saved location using bounded navigation and engage locally visible threats using existing combat rules. They do not follow hidden live cargo positions. After 900 ticks, or loss of the staging stronghold, survivors withdraw; arrival at their deployment positions restores one reserve per surviving unit if the stronghold still belongs to Dominion. After 450 withdrawal ticks remaining actors disappear without a reserve refund. A 900-tick cooldown follows the mission. Existing night raids remain separate.

A bottom-HUD scout warning, recent sighting in Fleet, tactical sighting cross, detected raider markers and world-side raider indicators improve readability. Munitions works show a short production pulse only after an actual crate is manufactured. This is modest animation polish, not a new sprite atlas.

Save format v25 persists the report, timers, party members and staging sector. v24 migration defaults to no strategic operation. Back up the original .sav and copy it to the new ROM basename with mGBA closed. Native testing: establish ammunition routes and nearby Dominion strongholds, observe scout sighting and preparation, escort the convoy, intercept or suppress the party, and cold-load during mobilization/withdrawal. Native performance, audio, complete inherited regressions and human balance remain pending.
