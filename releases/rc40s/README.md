# RC40S — Survival-Aware Military Service

32nd cartridge candidate, 16 MiB, GBA header revision 74, save format v51. This is a justified tactical-survivability improvement following repeated forward-service failures: units could continue fighting at critical health, choose nearby service points without the stock needed to complete repair, and automatically resume before health recovery was complete.

## Runtime changes

- Vanguard at 4/8 HP or lower and Siege at 7/14 HP or lower automatically enter the existing return-to-service state.
- Automatic and directed orders now use a distance-aware charge reserve for the selected service approach.
- Service selection prefers sites stocked for all outstanding needs (ammunition crate/recipe and raw repair feed), rather than a closer site unable to complete recovery.
- If no valid service destination exists, a returning unit holds rather than continuing combat.
- The saved tactical order and target are preserved. Automatic return clears only when charge is full, ammunition is at least the existing six-round readiness threshold when war supply is enabled, and health is full. Manual TAC_RECALL remains a persistent recall order.
- No new save fields, free resources, revival, raid changes or remote servicing.

## Build and validation

- Packed ARM build: passed; 16,777,216-byte ROM; GBA header revision 74 and header checksum passed.
- Complete source ZIP: 1,796 entries; ZIP integrity passed.
- Independent clean rebuild from the final source ZIP: byte-identical ROM, SHA-256 `5ec85b878ad83cdbf5984c650058f0489a7b2649f0f3fd89528b7443c6255d53`.
- RC40S controlled survival-service tests: 10/10 passed.
- Inherited focused tests: RC40P 8/8, RC40Q 8/8, RC40R 14/14 passed.
- RC38B/C/D tactical-order, escort, reserve and local-assembly tests passed in a focused run.
- Historical test_rc22 and test_rc23 menu_page==10 assertions fail identically on RC40R and RC40S. Historical test_rc35d passes its first three tactical assertions, then fails its obsolete SAVE_VERSION==44 assertion on both parent and candidate. test_rc25 timed out; no pass claimed.
- These are bounded focused results, not full inherited regression acceptance or native gameplay acceptance.

## Outstanding gates

- Earned natural combat loop: engagement, survival-aware withdrawal, physical crate rearm, powered health recovery and redeployment while renewable maintenance is active.
- Continuous feeder protection, physical moving-carrier destruction and uncontested territorial sovereignty.
- Full inherited 83-suite assertion reconciliation and recovery of exact RC35F.1 / RC36A serializer dependencies.
- Native mGBA gameplay, input/audio/frame pacing, FLASH1M v51 cold save/load and multi-night acceptance.

No campaign .sav file was accessed or modified. RC40R ROM/source were moved to recoverable Drive Trash only after the complete RC40S ROM and source ZIP were uploaded and their Drive SHA-256 metadata matched the local artifacts.

## Verified Google Drive delivery

- [Complete ROM](https://drive.google.com/file/d/1Lj9ybpgUp6Cb7tQf8_v73zcS2jWuSmIo/view) — 16,777,216 bytes; SHA-256 `5ec85b878ad83cdbf5984c650058f0489a7b2649f0f3fd89528b7443c6255d53`.
- [Complete source ZIP](https://drive.google.com/file/d/1yfTNIQSr6yncuOE15BwnVHEVr3_TUT3L/view) — 54,373,069 bytes; SHA-256 `70f0b6727fef6c958cd46135c5be4c15fc7047bd2b2dd0318b69a62961083170`.
- [SHA256SUMS.txt](https://drive.google.com/file/d/1SvZxyLUFEYfa3YmjMzbY2yC5zIgeS-d3/view).
- [Transfer folder](https://drive.google.com/drive/folders/1l9Auuf_ftPY-7xCEqa3ykXI0KPujv7bQ).
