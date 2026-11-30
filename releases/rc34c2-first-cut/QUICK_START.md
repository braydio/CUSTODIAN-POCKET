# CUSTODIAN: Outpost — Quick Start (RC34C.2)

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
3. Face a machine and R > Inspect to check its power and buffers. R also switches appropriate machines off/on, rotates transporters and changes splitter outputs.
4. Build batteries and a turret before nightfall; retain scrap for repairs. Raid WARN means incoming; RET means retreat. Use the new Journal to review warnings.
5. Discover relic sites and research at a powered terminal. Use regional trade and licenses only when ready for expansion.

The full cumulative Field Manual contains historical release details and older menu paths; this quick start supersedes those navigation paths. Native emulator acceptance remains pending. Back up your battery `.sav` before updating; RC34C.2 retains RC34C save schema v36.

## Power view (RC34C.2)

Tap L > Show power overlay to see electrical states while playing. Tap L again and choose Hide power overlay to turn it off. Or open Start > Industry > Power view; left/right selects an electrically connected grid, A toggles the overlay and resumes. The closest grid is selected initially. White underlines mark the selected grid; the overlay also displays other visible grids.

Cyan watts are allocated consumer demand or current solar generation, red zero means a consumer lacks power, O means manually off, P means held by nighttime reserve, X means disabled, and R is an energized relay. Battery + means charging, - means discharging, F full, I idle with charge, 0 empty; a disabled battery is marked X. Charge bars and charge/discharge indicators remain visible in normal play. Numbers show electrical allocation, not whether the factory has ingredients or output room. Grid identity is the anchor coordinate; it may change after rebuilding connections.

The grid report shows generation, allocated fixed load, eligible requested load, stored and installed capacity in watt-seconds, currently available battery output in watts, estimated net charge/drain at the displayed fixed load, and estimated energy required for the full 90-second night. Optional courier charging, munitions and workshop servicing are not included in fixed-load estimates; disabled batteries retain energy but cannot supply it. Overlay and selected grid are transient preferences. Battery flow markers reflect the last allocation or topology preview; the report is an estimate, not a historical meter.

A standard battery holds 360 Ws and supplies at most 4 W; an advanced battery holds 720 Ws and supplies at most 8 W. A 3 W turret needs 270 Ws for a full night. One fully charged standard battery can support it. Two 3 W turrets need 540 Ws and 6 W output; use two standard batteries or one advanced bank, allowing for other loads. A solar array supplies 4 W day, 2 W dusk/dawn, zero at night. Leave spare generating capacity to recharge the battery. The night reserve policy, if enabled, excludes ordinary machines from the night estimate. Separate grids remain separate unless actually connected by the existing topology rules.
