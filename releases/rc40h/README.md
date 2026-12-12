# RC40H — Aerial Evade V4

Complete packed 16 MiB ARM cartridge and complete source ZIP; clean extraction reproduced the ROM and generated sprite header byte-for-byte. RC40H is the 21st delivered candidate. RC40G is preserved.

Owner-provided body-only render archive retained verbatim in animation_sources. All 219 manifest entries verified, including 216 transparent 256x256 PNGs (8 directions x 27 frames, 24 FPS). The supplied metadata identifies a local Blender action; the .blend itself was not supplied or inspected. evade_art.py uses existing locomotion grade, fixed palette, premultiplied resizing and alpha cleanup. 52x52 canvas with anchor (26,43), 584064 packed ROM bytes, all frames nonempty and within bounds. No added VFX. Native visual approval remains pending.

Existing L + direction dodge keeps its 4 simulation ticks of movement/immunity, stamina cost24 (16 with greaves), and 16 tick cooldown. Body presentation compressed from source1.083s to at most16 ticks at30Hz (~0.533s); early source poses sampled during the four actual movement ticks, then interruptible cosmetic recovery. No movement lock, collision, combat, damage or economy change. New actions cancel cosmetic recovery. Mid-dodge reload resumes existing phase; post-dodge cosmetic recovery is not serialized. Save v50 unchanged, header revision64.

Exact RC40G vs RC40H differential host test compares136 observations including serialized state CRC, eight direction movement, wall sweep, immunity boundaries, costs, immediate walk/attack/pause, greaves, save replay and actual prior v50 disposable campaign load (CRC130ef96f). All matched. Host rendering confirms all eight directions. Original83 root tests unchanged, not rerun as full inherited sweep. EWRAM252844, IWRAM21660 code+2400 BSS (516 below safe24576). No native timing or full acceptance claim. Native mGBA unavailable and connector lacks release binary upload; Drive artifacts, not GitHub release assets.

- [CUSTODIAN-GBA-v1.0.0-rc40h.gba](https://drive.google.com/file/d/1x9Lkn-NdOUDkU1-PmaFSAfgENlXfKbUm/view) — 16777216 bytes, SHA256 `9b77511a008c51cb1df2736346ffe27ab281a81180a3bbd2ea6abccc47128588`
- [CUSTODIAN-GBA-v1.0.0-rc40h-source.zip](https://drive.google.com/file/d/1x9qDT6mR2oYQ02f0lVYoM1cCshjj-ahh/view) — 54357512 bytes, SHA256 `9f013d393ed6846c777e773b3f5388b98bceaa32055ebb6d14fbd71a4eb83d71`
- [RC40H-aerial-evade-evidence.tar.xz](https://drive.google.com/file/d/1ryFi4M-hsFLRSx50M-rKs8TaEuDxFCQv/view) — 293996 bytes, SHA256 `aa61f1b7008be04614077f2cf8434d3f845e225472051d3a810caffa6c783d0b`
- [RC40H-SHA256SUMS.txt](https://drive.google.com/file/d/1k-FKrAofMMP0HPzlZTy_-8GUbVaZVm-p/view) — 302 bytes, SHA256 `c8eb7a1f4120f3a7d11931f5c2921e1f8ab61c745ef94f1fc03a1540f4e7901a`
- [RC40H-aerial-evade-sprites.png](https://drive.google.com/file/d/1l7Adqfv0DKjQEGnAlhqblmugaZeRpo4q/view) — 36081 bytes, SHA256 `75c8ce74eebc2058bfb572808893e0bf0c389fb3a293973249f8d49fb720aa68`
- [RC40H-aerial-evade-runtime.png](https://drive.google.com/file/d/1an0yGG1-obABps-hjUf2G-XyrySbe9Os/view) — 219526 bytes, SHA256 `f03e5537c7a64e2b0e24faeab897b763f72e2abfe7ddcf518c989823afa91951`

Evidence contains57 hash-verified payloads, exact import metadata, production patch, host probe and traces, actual disposable save, frame captures and clean rebuild logs. Complete source includes replay instructions and unmodified input render ZIP. No personal save used. Character animation VFX are a distinct future roadmap track.
