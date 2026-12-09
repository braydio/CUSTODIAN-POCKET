# RC35C.1 — The Fracture

Cinematic-only candidate based on checksum-verified RC35C (SHA-256 8d9457c3b24ba2e78c0aeaac90b5d9a807a14d1b989552dc8448e4833a172883).

- Cold boot: intact city, transport and clouds, destabilizing double-ring Lattice, one whiteout, identical camera over ruins and drifting ash, then existing title menu. 108 frames at one frame per five display refreshes (approximately 9.04 seconds). Start or A skips; release before title input. Return to title does not replay the intro.
- Native mode 4 double buffering and DMA3; palette and PSG routing restored on exit. Dedicated synthesized hum, rising tone, impact and sparse aftermath noise. Audio is provisional, not native-listening verified.
- Original procedural pixel art: `fracture_art.py` is editable; generated palette/frames and preview are reproducible with Pillow. `fracture.s` embeds frames in ROM. Future authored art can replace this generator without changing gameplay. Art is provisional and not the approved Scene Composer Lattice model.
- Save format v38, gameplay, existing title menu and world RAM unchanged. Back up cartridge saves before upgrading; use in-game Save world rather than emulator states.
- Build: `python build.py --packed`. Test: `python test_fracture.py`, `python test_rc35c.py`.
- ARM7 packed build, header checksum, asset/skip/timing fixture and RC35C approachability regression passed. Native mGBA/Pizza Boy playback, audible cues, migration on device, full regression and clean rebuild remain unverified. Separate Combined Arms milestone remains queued.
