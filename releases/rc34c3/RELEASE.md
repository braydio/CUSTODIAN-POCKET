# RC34C.3 — Consolidated Power View

## Source reconciliation
Three distinct RC34C.2 runtime variants were identified. Exact canonical GitHub source was recovered from RC34C.1 (source SHA-256 13f051c068b94976e1e058399798766ced80587b01a88c165e5d0d8c2a558b8a) and checksum-verified compressed delta (SHA-256 fdf75c809e5ee5df869575ff1d7091c2360419c4b34558447783a6bbcd1a120b). Its rebuilt ROM matches published SHA-256 6fabb438bfdf5d414313a26fb52e35ba2f326862f992025f3ba8c06d388201eb. The two other source archives have SHA-256 60869bcb91534f8c029ed2ce3e7bb6002ccff2cad43fd3f314c675dd4ba6b3fb and b9b3154a7a6846bde63817e65ad44f3efc26af7bde235717ea1b9d42c019276f. Source comparison found differences confined to power UI/input, version metadata and associated docs/tests; no independent gameplay systems were present in those variants. Existing RC34A/B/C/C.1 gameplay remains inherited.

- Retain canonical same-elevation grid detection, actual electrical state (including blocked/idle machines), stable direct command links, overlay legend and disabled-bank exclusion.
- Integrate variant contributions: live battery flow markers even outside overlay; current and maximum daytime generation, present and rated discharge limits, fixed-load estimated battery flow, full-night energy requirement, and pinning the selected grid. Retain canonical bank counts, margin, demand and endurance. Local overlay follows nearby grid unless pinned.
- Use RC34C.3 title and header revision 38, unchanged game code and save v36. No changes to underlying allocation, production, war or movement. Estimates remain fixed-load only; optional service draws and exact per-grid measured charge/discharge watts remain future work.

## Validation
Canonical ROM reconstruction checksum matched. Merged ARM build passed; focused power and 22-entry navigation, Dominion and regional industry host suites passed before the last presentation-only legend/report refinement. See validation for final focused rerun and clean rebuild status. Native emulator acceptance, full inherited suite, natural campaign and human readability remain pending. No v1.0.0 release. Next feature RC34D territorial counteroffensives.

ROM SHA-256: `0804537776459eaf1e440e4c6bb31e01bd9d8cab6fcae877a03f47232de25085`. Source ZIP SHA-256: `815cfe20056f8a7ae723c65fa2450731455f716d31c8ff7b62a0114baddd4212`. Final focused power fixture passed with -O0. Clean archive rebuild pending. Standalone source archive delivered in chat; canonical source reconstruction uses RC34C.1 plus verified RC34C.2 and RC34C.3 deltas.
