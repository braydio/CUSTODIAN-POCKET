# RC33A — Batch Industrialization

F01 first gameplay slice on RC32, not the entirety of RC33. Two independently constructible, tier-2 batch processors: refinery (3 scrap → 2 metal, 4 W) and heavy factory (2 scrap + 3 metal → 2 electronics, 5 W), each with eight-output capacity and separate production progress. Existing regional bonuses apply. West input/east output conveyors, construction costs, collision, power demand, blocked batch handling, regional reporting and persistence are integrated. Provisional native indexed art only. No new 3D assets or liquids.

Focused final host suite passed; RC32 passed before the final UI-only refinement. Final parallel RC20/31/32 rerun timed out without results. Native ARM build passed. Native emulator acceptance and full inherited suite pending. Save v29, v28 migration tested.

Next art cycle: ART-S01 vehicle assembly plant calibration, followed by warehouse and workshop. Next gameplay work: complete F01 with power, warehouse, logistics, fortified infrastructure and independent military queues in bounded slices. No prior scope dropped.

Final clean source rebuild: byte-identical. Exact 15-file textual delta verified on GitHub. Standalone baseline and ROM remain in chat; restore.py requires the exact RC32 source archive.
