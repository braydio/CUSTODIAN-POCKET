# RC40D — four-route logistics candidate

Complete packed ARM cartridge and complete source ZIP. Clean extraction rebuild reproduced every ROM byte. The frozen RC40C is unchanged. RC40D is the 17th cartridge candidate, not a full release acceptance declaration.

Four independent single-material custom routes and paid vehicles; added slots initially empty and disabled. Fair four-slot priority rotation, route/fleet navigation and four command rows; all-pair dock uniqueness; preserve existing cargo, reserve and readiness rules. Only six production/build files changed. Save v47 retains the existing dual-bank FLASH1M schema and the original two-slot encoding for v1–46. Migration preserves older bank byte-for-byte and initializes new slots empty. Back up saves before upgrading; RC40C cannot read v47, and downgrade is not guaranteed after both banks are rewritten.

63/63 migration fixtures passed (46 generated schema versions, one two-route in-flight v46 fixture, six archived historical and ten paid v46 checkpoints); each checked against parent legacy CRC, alternate-bank save, independent cold load and corrupted newest fallback. Four active synthetic flows each delivered two units with exact accounting, fair scarce cargo arbitration, priority and recall, module/proof persistence and physical menu wrap. 54/54 affected current-contract tests passed after one retry of obsolete RC18 assertion; both attempts retained. This is not a complete inherited regression rerun. Original RC40C 34/42/1/2 and 45 supplementary reconciliations remain separate.

Actual paid campaign branch migrated, preserved both existing metal routes, commissioned two additional paid vehicles and munitions retrofit. All four assignments enabled; four ammo crates delivered during twelve cycles and cold restoration CRC 94144568. Other three delivered zero; two target stocks met, electronics destination full and source charge zero. First combined assertion failed and retained. Simultaneous renewable four-flow campaign readiness and repeated powered natural defense remain open.

EWRAM 252844/262144 (9300 free); IWRAM code 21544 + BSS 2384 (648 below safe 24576 ceiling). Native mGBA unavailable and GitHub binary upload connector absent, DNS unavailable. Private Drive copies verified against local hashes; not GitHub release assets.

- [CUSTODIAN-GBA-v1.0.0-rc40d.gba](https://drive.google.com/file/d/19BPlSBqyKmhU4KFKUlVe7uhdweIjeRTY/view) — 16777216 bytes, SHA256 `94d026f719fe443d73fbe4e1e4704f69fdad1173572c9bac4f3009dc24d37dba`
- [CUSTODIAN-GBA-v1.0.0-rc40d-source.zip](https://drive.google.com/file/d/17elZPRLQTE3bQCdog6sDHVEtsLrxMTzO/view) — 46924183 bytes, SHA256 `da4fff1846a1c99044cb5aaa3a9a1750714b03207ff8757e3448fb86909146d2`
- [RC40D-route-expansion-evidence.tar.xz](https://drive.google.com/file/d/1-SdE3OXNMa6o101o_end1OzKFgpG-HJA/view) — 134908 bytes, SHA256 `b1f458bb03d270e6e3c6faf2f930fe6a4e65d0968cf5492b83bae5f4e6343673`
- [RC40D-SHA256SUMS.txt](https://drive.google.com/file/d/1-XD9kt1eOh44ZDOSHy5kMv3QmfaAbBoC/view) — 305 bytes, SHA256 `87d9a5b38b348d192a5fbfa35956d0ae6962b7dce23dc6d71330358531441054`

Evidence includes 403 hash-verified payloads, production patch, fixture matrix and subprocess receipts, affected replay scripts/logs, failed variants, paid campaign checkpoints, rendered UI and clean build logs. See validation.json and source qualification/rc40d/README.md for replay. No personal saves altered.
