# Binary publication handoff (pending)
The GitHub connector does not provide a local-file release upload operation; the build sandbox cannot resolve github.com. Do not mistake the runtime delta and checksum record for a published binary release.

Download the exact GBA and standalone ZIP from the development chat. On an authenticated workstation in the download directory, retrieve SHA256SUMS from this directory on main and verify:

```bash
gh api repos/braydio/CUSTODIAN-POCKET/contents/releases/rc36a/SHA256SUMS --jq .content | base64 -d > SHA256SUMS
sha256sum -c SHA256SUMS
gh release create v1.0.0-rc36a CUSTODIAN-GBA-v1.0.0-rc36a.gba CUSTODIAN-GBA-v1.0.0-rc36a-source.zip SHA256SUMS --repo braydio/CUSTODIAN-POCKET --target main --prerelease --title "RC36A — Living Civilization" --notes "Host-verified candidate; native acceptance and live campaign migration pending."
```

If tag already exists, inspect its target and assets; do not overwrite conflicting assets. Verify downloaded release assets again after publication. The intended tag is not verified live. Keep live saves outside source extraction and use a stable cartridge basename or explicit mGBA save directory. Back up the current battery save before Continue. Never use an old emulator save state for migration.
