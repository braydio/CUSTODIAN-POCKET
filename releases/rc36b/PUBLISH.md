# RC36B binary publication and native handoff (pending)
Verified local ROM and complete source ZIP are not uploaded. Connector provides Git commits but no release asset transfer; direct GitHub DNS unavailable. Download both exact artifacts from development chat. From authenticated workstation:
```bash
git pull --ff-only origin main
gh api repos/braydio/CUSTODIAN-POCKET/contents/releases/rc36b/SHA256SUMS --jq .content | base64 -d > SHA256SUMS
sha256sum -c SHA256SUMS
# Pin the roadmap/release-record commit after checking main.
gh release create v1.0.0-rc36b CUSTODIAN-GBA-v1.0.0-rc36b.gba CUSTODIAN-GBA-v1.0.0-rc36b-source.zip SHA256SUMS --repo braydio/CUSTODIAN-POCKET --target "$(git rev-parse HEAD)" --prerelease --title "RC36B — Frontier Exploration" --notes "Host-verified candidate; native acceptance pending."
```
Inspect existing tag/assets before creating; never overwrite conflicting assets. Verify downloaded digests in a fresh directory. The source ZIP includes rc28/fixtures/disposable-v42-pinned.sav, SHA256 79d53428c16834a8667ea6b35f896dfb25bc646e83af21fc2c82385aae396c65. Stage a fresh disposable directory with a COPY named custodian.sav alongside custodian.gba, configure mGBA saves same-as-ROM, Continue, verify prior Chapter V/civic population 4 and pin 19, recover adjacent Reclaimer vault using A, explicitly save, close and reopen, Continue, verify ruin and prior state persisted. Record version, capture, before/after digest, checkpoint versions and cold reload. Do not touch persistent directory or publish personal save. Repeat disposable v41/v42 fixtures as needed. Full native acceptance and authentic campaign remain separate.
