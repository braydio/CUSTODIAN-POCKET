# RC35F.1 — The Operator's Field Journal: Quest Book
Owner request, 2026-12-10. Planned next dedicated approachability candidate after RC35F, before RC36A; additive to all existing UX-11–15, RE/CE, RC36–38 and CIN-001 work. Inspired by the guided quest-book experience in modded sandbox games, not a copy of external assets or text.

## Initial implementation (RC35F.1)

[Release and evidence](../../releases/rc35f1/RELEASE.md). Four chapters, 16 goals, actual event/state completion, once-only modest material rewards, pin, v41 migration; no hard gating. Military/frontier/Ascendancy chapters, richer dependency presentation, full-night survival, advanced goal coverage and native beginner acceptance remain open. The proposed targets below remain authoritative for later slices.

## Player experience
Open Start > Journal > Quest book; retain Next objective as direct shortcut or link to active quest. Organize by chapters with prerequisites, visible progress, a short explanation of why each goal matters, how to complete it, and optional achievements. Show locked, available, in progress, completed and reward claimed states distinctly. Allow several available goals, choose/pin one; optional hints and concise notifications, no forced linear tutorial, modal interruption, or artificial lock on existing sandbox building.

Proposed chapters and actual milestones:
- First Outpost: harvest resources, build powered extractor, connect a directional belt to storage, observe real delivered scrap, produce metal/electronics.
- Keep the Lights On: connect a battery to a real grid, charge it, power a turret through a night, repair damage.
- Industrialization: complete research tiers, operate a refinery and heavy factory, use output targets, establish wet refinery with actual fluid delivery.
- Regional Logistics: discover sites, complete a trade delivery, commission a license, manufacture a courier, complete a custom shipment and configure a stock target. Sector stock goal must reflect actual stock, not just setting a target.
- Military Readiness: manufacture Vanguard/Siege, issue real orders, enable a repeat target and complete a replacement, manufacture/transport ammunition, replenish at service depot.
- Frontier: discover/secure a sector, defeat guardian, reclaim a relay, establish a powered forward base. Later chapters expand with RC36 settlements/exploration and RC38 Ascendancy.
Initial slice prioritize First Outpost, power, early research and first logistics; later chapters only mark quests available for implemented mechanics.

## Implementation and acceptance
Stable quest IDs, compact completion and claim bitsets plus bounded counters/event hooks as needed, no new world-sized arrays; inspect save budget before schema changes. Complete using actual simulation outcomes or explicit state predicates, not unrelated structure presence. Recognize already-achieved verifiable milestones on existing save migration; historical events not provable remain uncompleted, never invent achievements. Reward proposal: optional modest material packs, salvage or informational achievement titles, not mandatory for existing progression. Claim once, persist claim atomically with inventory; full inventory leaves claim pending. Avoid repeat farming through demolition/rebuild, save/load, or repeated claim. Separate permanent achievement from live operating status. No reward/quest dependencies that create a circular unlock or softlock. Use readable native 240x160 chapter list and detail screens, scrolling, progress count, explicit controls, correct back/resume, accessibility and existing pause semantics. Preserve all existing journal/command functions and save migration. Host tests for prerequisite transitions, actual production/delivery, reward exactly once, full inventory, cold load, old save migration, and no false completion. Native beginner playtest: first chain, power and first shipment using quest book alone; record assistance and time. No final acceptance until native performance/readability and relevant regression gates pass.
