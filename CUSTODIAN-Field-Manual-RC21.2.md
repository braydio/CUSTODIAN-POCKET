# CUSTODIAN: Outpost — Cumulative Field Manual

**Edition RC21.2 | Foundations & Roads** · Living player reference. This manual describes the currently implemented game, not the future roadmap. Earlier milestone guides are retained as historical release notes; use this edition for current controls. Native mGBA acceptance is still pending.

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

Catalogue: L/R categories, D-pad choose item, A select; in placement D-pad moves cursor, A builds, B returns to catalogue, Select exits. The Removal category requires two deliberate A presses. B returns from most menus. In context, choose actions with up/down, A confirms: inspect, collect/use, repair, insert, recover input, manual raid (turrets), exchange fragments (terminal), as applicable. Menus freeze simulation except active placement gameplay. Routine notices are in the bottom HUD strip.

## 3. Build, materials and production

Construction catalogue shows material costs and requirements. Foundations, roads and walls, gates, conduits, four directional conveyors, splitters/mergers, solar arrays, extractors, storage, two fabricators, turrets, batteries, lamps, research and advanced structures are available. Solar arrays, extractors, storage and fabricators occupy 2×2 tiles. Other ordinary structures occupy 1×1. Elevation crossings require stairs/ramps; raised construction requires the designated flat area. Closed gates and solid structure footprints block movement. Open gates have physical posts; enter down the center opening. Do not attempt placement where your feet overlap a solid footprint. Some inventory-bearing or assigned structures cannot be removed until cleared or their routes are disabled and idle.

### Prepared surfaces (RC21.2)
Select > Structures > Foundation or Road. Both cost 1 stone per tile and automatically connect to cardinal neighbors at the same elevation. Foundation is full-width industrial flooring; road is a narrower marked transport lane with corners, end caps, T-junctions and crosses. Foundations and roads are optional and can be built over one another or removed with the confirmed Removal tool (no material refund). Ordinary buildings can be placed over either surface; demolition leaves a foundation. Neither surface changes elevation, removes obstacles or provides structural armor.

Operator movement (pixels per 30 Hz simulation step, cardinal): natural 4 walk / 8 sprint; foundation 5 / 9; road 5 / 10. Dodge is unchanged. Couriers entering a road tile reduce the configured step delay by 2 ticks, minimum 1; charge consumption per tile is unchanged. Regional and custom couriers benefit. Existing route planning still chooses a shortest permitted path, so build roads on an actual route, shown in the expedition map; longer paved detours are not preferred automatically. Roads do not alter threat avoidance, collision, power or cargo accounting. Connect roads to depot perimeters, checkpoints and service stations. Roads themselves need no power.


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

Start > Save world; wait for success before closing mGBA normally. Continue from title loads newest valid checkpoint. Flash 128K (131072 bytes), two alternating banks, CRC and commit marker. RC21.2 writes save schema v18 and reads prior versions; copy an existing `.sav` to the new ROM basename with mGBA closed and keep a backup. New Game does not immediately overwrite the previous checkpoint until explicitly saved. Audio settings in pause allow independent effects/ambience 0–4. Menu navigation freezes simulation; audio is quieted during pause. No native mGBA boot, sound, FPS or flash acceptance established here. Test at 1× speed, cold save/load (not emulator save states), safe migration/corruption on disposable copies, actual collision, combat and factory performance. Target approximately 100% emulator speed and 270 s cycle ±5%; prior frame rate and human balance gates remain pending.

## 12. Current boundaries and next milestone

Static cliff/water/ruin/deposit grid remains conservative; not every old scenery footprint is individually pixel-authored. Gate posts and 59 explicitly authored new grove trunks use finer ground collision for the Operator, while tile routes remain conservative. Some tall art is foreground/overhead; visual silhouettes are not whole-body colliders. New strongholds have ground collision, not 40-pixel solid boxes. Construction retains whole-tile footprints. Independent military units, expanded fortresses, renewable contracts, standalone field stations and authored weapon-bearing Operator animations are future scope. Next: RC22 Military Manufacturing. For release-specific changes and tests see the accompanying collision audit and prior milestone notes in source.
