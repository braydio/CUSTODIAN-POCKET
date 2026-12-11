# RC36C recovery — exact owner-supplied complete candidate

2026-12-11. Authoring chat URL not supplied. Parent authorization: 5e53dd092c29e975575a88896fe38826da6682b1. Source and cartridge received directly from owner and verified against both supplied SHA-256 fingerprints. This is a recovery and host-validation receipt, not a published release or native acceptance.

- Cartridge: CUSTODIAN-GBA-v1.0.0-rc36c.gba, 16,777,216 bytes, SHA-256 edae0020d3db9ac0e894f164151d63a66b45331107d339fe54d692fe158cf9f6.
- Full source: CUSTODIAN-GBA-v1.0.0-rc36c-source.zip, 46,631,945 bytes, 1,505 ZIP entries, SHA-256 69fb1bb0d3e95b424afbe14cec4d835c654e360f3c25357d3f42129d64bfa01a; CRC verified. Exact originals preserved.
- Independent clean packed builds twice with Swift LLVM 17.0.0, Python 3.13.5, Pillow 12.3.0: both 16 MiB, identical SHA-256 5cd9eec080693b2e40c2aabb9c8bb66d4ffb436841b4ddf84a1943cc494eb3b1; different from owner cartridge (7,869,804 differing byte positions). Do not replace the owner cartridge or assert exact reproduction of the LLVM 17.0.6 output.
- Inherited IWRAM assertion unchanged. Independent EWRAM 250676/262144; IWRAM code 21656 plus BSS 2348, 572 bytes safe headroom. Header CUDO, revision 44, checksum valid.
- test_fracture.py and test_rc21.py independently pass. Regenerated v44 beam fixture matches archived fixture. test_rc20.py passes stock/power/rate/route-state assertions then fails historical menu_choice==9 navigation assumption; fix test for actual modern command menu in RC36D, preserving behavioral assertions.
- RC36C release template describes face+A engagement, retreat, second phase locked beam, preserved repair reward and Relic Aegis (-1 incoming damage), v44 appended fields and legacy winner migration. No production art approval.
- Archived rc28/validation.json is an older 4 MiB receipt, not RC36C evidence. No native RC36C receipt or original exact build provenance supplied. No personal save used.

## Publication

The exact binary assets are available in the owner upload/local workspace but are not yet present on GitHub. This connected session can commit text but cannot stream the local 46 MB ZIP or 16 MiB cartridge to GitHub release upload endpoints. On an authenticated workstation with both original files, run the committed `stage-release.sh /path/to/artifacts`. This stages the full source and cartridge as draft release assets and redownload-verifies them, without overwriting existing assets. It does not assert native acceptance or publish the draft. Attach the original toolchain provenance and native acceptance receipt; pin the final tag to the exact final release-record commit and publish after required gates. Do not substitute the independently rebuilt ROM.

RC36D planning is in [RC36D_HANDOFF.md](../../docs/roadmaps/RC36D_HANDOFF.md); implementation is gated on owner native RC36C confirmation as specified in RC36C_HANDOFF.md.
