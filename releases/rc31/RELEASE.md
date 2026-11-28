# RC31 — Forward Operating Frontiers

- Powered Forward Command Post, commissioned on an existing beacon at research tier 2 (4 scrap, 5 metal, 3 electronics additional; Field upgrades L).
- 160 px same-level line-of-sight tactical surveillance, enemy and Dominion carrier contacts, stronger territorial influence before existing caps, and high-value target observations for existing Dominion strategic assaults.
- Distinct post art and signal animation, tactical and regional map markers; existing lamp collision and 1 W power demand retained.
- Four persistent recoverable carrier wrecks (latest plus three archived), three scrap apiece; inventory-capacity check, one-time collection, oldest displacement above cap.
- Save v27; host v26 migration and multi-wreck/post round trip passed.
- RC29, RC30 and RC31 host tests passed; native ARM build and byte-identical clean archive rebuild passed. Native mGBA, full inherited regressions and human balancing remain pending.
- This is a bounded first forward-infrastructure slice. Standalone new catalogue structures, enemy camps, dedicated convoy escorts, separate counteroffensive subsystem and historical intelligence log remain deferred.

ROM SHA-256: `686aac5dd97faeb782660adba792230f1c311405e126dbddcdb19e47f6e2d907`
Source archive SHA-256: `ab502ccd07e0af7dac84ea550e61cd461cdcf1650408e3d380df375ed3d89d53`
16,777,216-byte ROM; EWRAM 248,620 bytes allocated / 13,524 free. IWRAM code 17,372 bytes; BSS 2,024 bytes.

All 14 changed textual source, test and documentation files are preserved in the checksum-verified delta against RC30. The full baseline, binary artifacts and preview remain in the development conversation; this repository is not yet a standalone checkout. Use restore.py with the exact RC30 source archive.

## Proposed next milestone
RC32 Construction & Military Infrastructure: prioritize distinct, independently constructible military structures with real resource, power, production, collision and persistence contracts. Consider dedicated assembly facility, ammunition warehouse, observation tower and defensive bunkers; deliver in tested bounded slices rather than cosmetic placeholders.
