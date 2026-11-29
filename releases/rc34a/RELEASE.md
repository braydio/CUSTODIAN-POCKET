# RC34A — Fluid Transportation & Processing

First fluid-industry slice, based on the exact RC33E archive. Gameplay development is independent of PT1 and the artwork stream. Native acceptance remains pending.

## New construction (Tier 2, Fluids category)
| Building / selection | Runtime kind | Footprint | Scrap / stone / metal / electronics | Integrity | Power | Water capacity |
|---|---:|---|---|---:|---|---:|
| Pipe north/east/south/west (44–47) | 64–67 | 1×1 | 1 / 0 / 1 / 0 | 4 | Passive | 4 |
| Water pump (48) | 68 | 1×1 | 4 / 2 / 4 / 2 | 8 | 2 W | 4 |
| Water tank (49) | 69 | 1×1 | 4 / 3 / 4 / 0 | 10 | Passive | 32 |
| Wet refinery (50) | 70 | 2×2 | 8 / 4 / 8 / 3 | 14 | 5 W | 8 |

- Actual water terrain on the west side of a powered pump is the renewable source. The pump sends east. A pump built away from water remains dry; its inspection identifies the missing intake. Pumps draw up to one unit each eight simulation ticks (3.75 units/s nominal), subject to their capacity and power. R > Pause pump stops extraction and discharge; Resume pump restores it. The 2 W allocation is retained in standby under the existing grid policy.
- Pipe output direction is selected at construction; pipes accept cardinal inputs except through their output face. Tanks accept west and output east. Wet refinery receives water only through the south-west footprint cell from a north-directed sender. Solid scrap still enters on the west; metal exits on the east. Pipes are walkable; pumps, tanks and refinery are solid. Pipes have real connection masks and direction marks, plus a buffer indicator.
- Every eight simulation ticks, each enabled sender offers one unit from its starting buffer. Transfers commit against remaining receiver capacity. This is a deterministic bounded directional buffer system, not pressure/equalization physics. Contested inputs cannot overfill; no guaranteed fair sharing or split-output junctions yet. Same-elevation adjacency is required. A damaged disabled segment retains its water and stops transfer; repair restores flow. Existing power, production target and logistics rules remain. No new world-sized allocation.
- Wet refinery consumes exactly 2 scrap + 2 water to produce 2 metal per completed batch; 120 ticks nominal (4 s at 30 Hz), 90 ticks with existing applicable regional bonus. 8 metal output capacity; 8 raw input capacity. No water or scrap consumed when power, input, output target or output space blocks a batch. Manual solid recovery cannot convert water into carried electronics. Full nodes backpressure upstream. Explicit R > Drain water discards that node's entire water buffer (no salvage); pause or disconnect inflow first. Demolition refuses nonempty buffers. Water does not travel in solid cargo, couriers or portable inventory yet.
- Save v34 uses existing per-building arrays and new type IDs. Pump pause, fluid volumes, output targets and batch progress persist; v33 migration retains old worlds. Existing night reserve pauses pump/refinery if applicable. No new fluid types or regional contracts yet; RC34B will introduce exclusive regional processing and finite trade/demand. Multi-fluid mixing, valves, branching output and pressurized networks are later design work.

## Validation
Host tests: RC34A focused, RC33E, RC33D (standalone retry after killed parallel compiler), RC33C, RC33B, RC33A (`test_rc33.py`), RC32 passed. Focused fixture: construction/costs, four-port flow, full 52-unit chain, contested merge, zero input at dry/unpowered source, exact consumption, solid conveyor input and output to storage, output targets, power interruption, disabled pipe repair, true authored elevation boundary, explicit draining and removal, v33 migration, v34 persistence. A full pump → east pipe → tank → north pipe → wet refinery chain constructed and producing metal at authored Drainage Basin shoreline (107,84), with a local industrial power station. Fixture uses seeded materials and manually supplied refinery input, not a natural campaign. Native boot/audio/FPS, cold save/load, legacy migration/recovery, natural raids and human balance remain pending. See validation JSON for exact build and rebuild evidence.

Next planned feature: RC34B — Regional Industrial Specialization. Keep testing and artwork workstreams separate; no playtest tooling or artwork project changes in this slice.

Clean packed rebuild: byte-identical. ROM SHA-256: `3e65a3e31fd0fe477338a8ce5081f4babb02a99d9b61fd6905a6e2692dd7eebe`. Source ZIP SHA-256: `f66c42987d826ec30e519be71e129f344bd3ef846adbcb50d90c1c7951227e71`. Full standalone source/ROM supplied in chat; source reconstruction requires exact RC33E baseline. Preview PNG is separate from textual delta.
