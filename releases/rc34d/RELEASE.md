# RC34D — Territorial Counteroffensives

First territorial warfare slice, based on exact RC34C.3 archive SHA-256 815cfe20056f8a7ae723c65fa2450731455f716d31c8ff7b62a0114baddd4212.

- Vacant sectors retain influence rather than drifting to neutral. Contested sectors still reflect simultaneous friendly/hostile presence. Each live friendly military unit adds two influence pressure per five-second strategic update, capped with infrastructure pressure at 12.
- Destroyed enemy camp sectors are retaliation targets under existing remembered-target selection. A retaliation requires a surviving Dominion-owned camp/hub with at least one supply and reserve; successful launch spends one supply in addition to existing unit reserve costs and requests one extra attacker, bounded by the existing five-slot plan. Failed staging spends nothing. Existing night schedule and withdrawal remain.
- Territory report names threat bands Dormant (0–14), Aware (15–34), Contested (35–59), Hostile (60–84), Siege (85–100). These are threat labels, not separate AI state machines.
- History records sector secured, control lost, escalating threat and counteroffensive launch with actual affected sector. Other legacy events retain operator-sector attribution. Save v37 extends accepted event codes; v36 migration tested.
- No new artwork families; existing territory UI and actors reused. No new world arrays.

Validation: final ARM build, focused occupation/retaliation/save/migration fixture, RC34C supply/escort/history/reticle regression, 22 command destinations and power fixture passed at host -O0 (version assertions updated). Natural campaign balance, physical long-distance deployment from camps, independent escalation AI, full intelligence fog, native emulator acceptance and full inherited regression remain pending. Counteroffensive actors still stage on existing offscreen ingress near targets, not at the supplying camp itself.
