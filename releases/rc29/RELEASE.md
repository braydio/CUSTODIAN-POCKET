# RC29 — Strategic Warfare & Living Frontlines

Release candidate; not a fully accepted v1.0.0 release.

- Persistent Watcher convoy sightings, six-second preparation, and funded two-unit raids staged at Dominion strongholds.
- Local observed-position movement, existing threat/combat rules, bounded retreat and survivor reserve refunds.
- Bottom-HUD scout warnings, Fleet sighting report, tactical and in-world raider markers, actual production-driven munitions visual pulse.
- Save v25; host v24 migration and active-operation round trip passed.
- Native cartridge built; RC26–RC29 host suites passed. RC25 rerun timed out and full inherited suite remains pending.
- No new camps, large formations, theft, permanent wreckage, or complete sprite overhaul. Native mGBA acceptance and clean archive rebuild pending.

## Integrity

RC28 baseline source archive SHA-256: `773d01dc9a3c4e91183f63c0ed6808faadb03b3f3afe80ebc1560e0900e0c9b5`

RC29 ROM SHA-256: `87b71b2654e096184ebaf1ddc95db7103e1c6ab5d65e5191b1c9e5b081579ac2`

ROM bytes: 16777216; EWRAM allocated: 248620; EWRAM remaining: 13524. Header checksum valid.

The full source archive, ROM, cumulative manual, preview and patch are provided in the development conversation. This release record does not imply that the complete RC28/RC29 source tree or binary release has been imported into GitHub.


## Local consolidation

The source tree was reconstructed from the exact RC28 archive and the committed RC29 delta. A local source archive is retained beside this record; its checksum is recorded in `CUSTODIAN-RC29-validation.json`. A local packed rebuild produced a 16 MiB ROM, but its checksum differs from the release checksum, so it is not treated as the canonical RC29 cartridge. The RC28 ROM remains the latest checksum-verified cartridge in the local release folder.
