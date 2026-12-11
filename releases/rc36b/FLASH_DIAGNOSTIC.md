# RC36B.1 — native flash-device diagnostic handoff (not a gameplay release)

RC36B is published and asset digests verified at https://github.com/braydio/CUSTODIAN-POCKET/releases/tag/v1.0.0-rc36b. Native blocker evidence: e709667ea0657f9c4492a9e7e424fd7c261feaf7. Native boot passed; Continue failed with Flash unavailable. No cold reload. Authentic campaign absent; do not touch persistent save directory. RC36C remains gated on native persistence resolution.

## Source finding
Exact RC36B ROM/source SHA256 8379c59d3b621cff8b823c0a5a9d25e4a1f0ad01a410485c15c0d3484c840a01 / 17ea07d4f5bc79cdb3665365701f30d255ad93f98b317505df0addaaa2f21014 independently matched local files; ZIP CRC passed. ROM game code CUDO, FLASH1M_V103 signature present. persistence.h flash_probe accepts only 0x1362 or 0x09c2 before save_scan can select banks. mGBA 0.10.5 GBASavedataInitFlash defaults auto detection to FLASH512 (Panasonic ID 0x1B32); a bank-1 selection can promote it to FLASH1M (Sanyo 0x1362). Actual device ID from the failed session was not measured. Mapping 128 KiB is insufficient evidence. Do not accept 0x1B32 as a 128 KiB device or bypass the guard.
Upstream exact-version references:
- https://github.com/mgba-emu/mgba/blob/0.10.5/src/gba/savedata.c
- https://github.com/mgba-emu/mgba/blob/0.10.5/include/mgba/internal/gba/savedata.h
- https://github.com/mgba-emu/mgba/blob/0.10.5/src/gba/overrides.c
- https://github.com/mgba-emu/mgba/blob/0.10.5/src/core/config.c

## Diagnostic cartridge
Built 16 MiB ARM ROM from the exact RC36B ZIP with two source edits: capture the raw probed ID and display it on the title, without changing probe acceptance, bank switching, persistence, game code or schema v43. Diagnostic SHA256 c378934dedf88034dfedc1179039043e138dcf10eef3103423839c8dda1870fc. Build/link passed; native execution not performed. Local diagnostic cartridge and patch attached in orchestration chat, not uploaded as a release. Reproduce from clean parent using build_flash_diagnostic.py in this directory. This is diagnostic-only, not an acceptance build.

## Exact next test
With all mGBA instances closed, stage the diagnostic ROM and a fresh copy of disposable-v42-pinned.sav (SHA256 79d53428c16834a8667ea6b35f896dfb25bc646e83af21fc2c82385aae396c65) as custodian.gba/sav in a new directory. From that working directory create an empty portable.ini marker and config.ini with root savegamePath set to the absolute disposable directory and section [override.CUDO] savetype=FLASH1M. mGBA 0.10.5 explicitly checks portable.ini in cwd before XDG paths; this makes the config location deterministic. Launch mgba-qt from that same directory. Optionally strace open/openat to confirm config and save paths. The chat staging script automates this; stage-only tested in temporary HOME. Record title DIAG ID and checkpoint label. Close without saving for diagnostic tests. Repeat with fresh fixture and no override if useful.
- 1362 + Checkpoint available: rerun unmodified published RC36B with same portable override and fresh fixture. Continue, verify prior civic and quest fields, recover adjacent vault, explicitly save, close, inspect header/CRC, cold reopen exact same directory and verify persistence.
- 1B32: 64 KiB device, override ineffective. Report config path/read evidence and raw ID. Next engineering action is a narrowly scoped compatibility probe that must re-identify a 128 KiB device before accessing slots, not accepting 64 KiB as valid.
- 1362/09C2 but no checkpoint: investigate bank reads and serializer validation, not manufacturer whitelist.
- Other ID: report it and stop; do not weaken flash protection.
The independent read-only fixture inspection verified bank 0 committed v42 generation 1, payload 7728 bytes and valid CRC, bank 1 erased. Native success requires a valid newly committed v43 checkpoint, previous valid checkpoint retained, actual cold Continue and preserved civic/quest/ruin state. No emulator savestates. No personal save publication. Keep RC36C paused pending result or explicit subsequent exception.

## Status
No fix claimed; no production ROM changes, no new release tag. RC36B published binaries remain immutable. The diagnostic binary is not a published binary release. Full regression, real campaign and final RC37 acceptance remain separate.
