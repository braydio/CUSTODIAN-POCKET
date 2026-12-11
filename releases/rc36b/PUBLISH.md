# RC36B publication and native handoff
Prerelease `v1.0.0-rc36b` is published at https://github.com/braydio/CUSTODIAN-POCKET/releases/tag/v1.0.0-rc36b, targeting `835b1ae05cc7bdb2a8b54d7ab744c08389608ef8`. ROM, complete source archive, and SHA256SUMS were uploaded and downloaded back; hashes and source ZIP CRC match this directory's manifest.

Native acceptance is incomplete. mGBA-Qt 0.10.5 opened the ROM and mapped the adjacent disposable v42 save, but the title screen reported “Flash unavailable”; Continue did not load the campaign. The save hash remained unchanged. A per-game `FLASH1M` override was attempted in an isolated config profile, but this run did not establish successful save loading or a cold reload. See `native-acceptance.json` and `native-launch.png`. The emulator is closed.

The source ZIP includes `rc28/fixtures/disposable-v42-pinned.sav`, SHA256 `79d53428c16834a8667ea6b35f896dfb25bc646e83af21fc2c82385aae396c65`. Continue native validation only in a fresh disposable directory with a copy named `custodian.sav` beside `custodian.gba`. Never touch the persistent directory or publish a personal save. Authentic campaign continuity remains unavailable.
