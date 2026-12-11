# RC35F.1 — exact binary publication handoff

Status: source delta, release record, validation and SHA256SUMS are committed. The complete cartridge and standalone ZIP were independently hashed and the ZIP passed CRC checks (1,421 entries); binary upload is **pending**, not a published release. The available GitHub connection cannot transfer these local binary files. No substitute build or LFS pointer has been uploaded.

Target GitHub prerelease tag: `v1.0.0-rc35f.1`, pinned to commit `0ffe55d499e59c137cb5a00978b5c7ca0de49141` (verified checksum manifest). Asset names:

- `CUSTODIAN-GBA-v1.0.0-rc35f.1.gba` (16,777,216 bytes)
- `CUSTODIAN-GBA-v1.0.0-rc35f.1-source.zip` (46,230,028 bytes)
- `SHA256SUMS`

On an authenticated workstation with both original downloaded files in the current directory:

```bash
set -e
gh api 'repos/braydio/CUSTODIAN-POCKET/contents/releases/rc35f1/SHA256SUMS?ref=0ffe55d499e59c137cb5a00978b5c7ca0de49141' --jq .content | base64 -d > SHA256SUMS
sha256sum -c SHA256SUMS
gh release create v1.0.0-rc35f.1 \
  CUSTODIAN-GBA-v1.0.0-rc35f.1.gba \
  CUSTODIAN-GBA-v1.0.0-rc35f.1-source.zip SHA256SUMS \
  --repo braydio/CUSTODIAN-POCKET --target 0ffe55d499e59c137cb5a00978b5c7ca0de49141 \
  --prerelease --title "RC35F.1 — The Operator's Quest Book" \
  --notes "Exact RC35F.1 cartridge and standalone source, pinned by SHA256SUMS. Save v41; native acceptance pending."
```

If that tag or release already exists, inspect its target and assets before adding missing files. Do not overwrite conflicting assets. After publication, download to a fresh directory and run `sha256sum -c SHA256SUMS` again. Intended release asset location: `releases/download/v1.0.0-rc35f.1/` (not confirmed live). Source ZIP contains `rc28/`; build with `python build.py --packed` there and compare the ROM hash. Keep persistent saves outside extracted source; back up the existing cartridge save before migration to v41. Do not load old emulator save states.
