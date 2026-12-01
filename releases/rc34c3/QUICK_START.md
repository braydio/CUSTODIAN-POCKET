# CUSTODIAN: Outpost — Quick Start (RC34C.3)

## Your everyday controls
- D-pad: walk and face targets. Hold A while moving to sprint; tap A to interact.
- B: punch; repeated taps chain attacks. Hold opening B for a heavy strike.
- L + direction: dodge. Tap L for utilities. L + B fires an equipped ranged weapon.
- R: manage the object you face (inspect, repair, insert, collect, switch or rotate as applicable).
- Select: construction; choose category with L/R, item with D-pad and A, place with A. B backs out.
- Start: open Outpost Command. B returns one level; Start resumes from any ordinary command screen. At the root, L saves and R opens the field guide. Wait for the save success message.

## Outpost Command — choose your task

| Category | Tasks | What to use it for |
|---|---|---|
| Industry | Factory overview; Regional licenses; Research; Field upgrades; Power view | Power, stock, production, regional unlocks and upgrading facilities |
| Logistics | Regional trade; Supply routes; Courier fleet | Trade contracts, your depot-to-depot transport, vehicles and upgrades |
| Military | Military overview; Assemble units; Give unit orders; Field upgrades | Threats and defenses, military production and tactical orders |
| World | Exploration map; Territory; Regional overview | Relic sites, sector ownership, enemy camps and regional infrastructure |
| Operator | Inventory; Equipment; Research | Carried resources, weapon/armor crafting and tech progress |
| Journal | Notifications; Field guide | Recent events and seven help topics |
| Save world | Save immediately | Write an in-game checkpoint |
| Settings | Audio settings; Return to title | Adjust sound or exit after confirmation |

A opens a task; R in a category opens the corresponding guide topic (Settings opens Start Here). Left/right pages through the guide. Existing screen shortcuts (such as Select cycling route tabs) still work, but are not required to find the screens. Some tasks need nearby powered buildings or research; the menu does not grant locked technology.

## Build your first economy
1. Harvest scrap and stone with A. Build a solar array, extractor and storage.
2. Connect extractors to storage or fabricators with correctly facing conveyors. Factory solids enter west and exit east.
3. Tap L > Power view ON to see power states; Start > Industry > Power view for grid totals. Face a machine and R > Inspect for buffers. R also switches appropriate machines off/on, rotates transporters and changes splitter outputs.
4. Build batteries and a turret before nightfall; retain scrap for repairs. Raid WARN means incoming; RET means retreat. Use the new Journal to review warnings.
5. Discover relic sites and research at a powered terminal. Use regional trade and licenses only when ready for expansion.

The full cumulative Field Manual contains historical release details and older menu paths; this quick start supersedes those navigation paths. Native emulator acceptance remains pending. Back up your battery `.sav` before updating; RC34C.3 retains RC34C save schema v36.

## Power planning
Standard solar 4 W day, 2 W dusk/dawn, 0 night; standard battery 360 Ws / 4 W max, advanced 720 Ws / 8 W max. Night lasts 90 s at normal speed. A full standard battery theoretically powers one 3 W turret for 120 s, or one turret + 1 W lamp for 90 s; no spare throughput in the latter case. Four solar arrays supply 16 W day, 8 W dusk/dawn; keep sufficient surplus to recharge. Separate grids remain genuinely separate unless linked through the game's existing topology.

Read the report margin as generation minus fixed load, not actual battery flow. The report shows estimated next charge/drain, available vs rated output, usable energy, 90-second night need and upper-bound endurance. Left/right (or R for next) switches grids; L selects the local or first grid. A toggles the world overlay, pinning the selected grid when enabling. Tap L > Power view to return to local highlighting. White underlines show highlighted grid members. Battery bars and charge/drain indicators remain visible in normal play.
