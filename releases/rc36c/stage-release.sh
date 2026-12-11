#!/usr/bin/env bash
# Stage exact owner-supplied RC36C release assets; never replace an existing asset.
set -euo pipefail
repo=braydio/CUSTODIAN-POCKET
tag=v1.0.0-rc36c
rom=CUSTODIAN-GBA-v1.0.0-rc36c.gba
zip=CUSTODIAN-GBA-v1.0.0-rc36c-source.zip
src="$(cd "${1:?usage: stage-release.sh ARTIFACT_DIRECTORY}" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
printf '%s\n' 'edae0020d3db9ac0e894f164151d63a66b45331107d339fe54d692fe158cf9f6  CUSTODIAN-GBA-v1.0.0-rc36c.gba' '69fb1bb0d3e95b424afbe14cec4d835c654e360f3c25357d3f42129d64bfa01a  CUSTODIAN-GBA-v1.0.0-rc36c-source.zip' > "$work/SHA256SUMS"
(cd "$src"; sha256sum --strict -c "$work/SHA256SUMS"; test "$(wc -c < "$rom")" -eq 16777216; test "$(wc -c < "$zip")" -eq 46631945; unzip -tq "$zip")
gh api "repos/$repo" --jq .full_name >/dev/null
if ! gh release view "$tag" --repo "$repo" --json isDraft >/dev/null 2>&1; then
  target="$(gh api "repos/$repo/git/ref/heads/main" --jq .object.sha)"
  gh release create "$tag" --repo "$repo" --target "$target" --draft --prerelease --title "RC36C — Relic Warden Progression (candidate)" --notes "Exact recovered owner-supplied RC36C candidate. See releases/rc36c/RECOVERY.md and validation-recovery.json. Native acceptance and original build provenance pending; do not promote this draft as accepted."
fi
draft="$(gh release view "$tag" --repo "$repo" --json isDraft --jq .isDraft)"
names="$(gh release view "$tag" --repo "$repo" --json assets --jq '.assets[].name')"
for asset in "$src/$rom" "$src/$zip" "$work/SHA256SUMS"; do
  name="$(basename "$asset")"
  if ! grep -Fxq "$name" <<<"$names"; then
    test "$draft" = true || { echo "Published release is missing $name; refusing to mutate it" >&2; exit 1; }
    gh release upload "$tag" "$asset" --repo "$repo"
  fi
done
mkdir "$work/download"
gh release download "$tag" --repo "$repo" --dir "$work/download" --pattern "$rom" --pattern "$zip" --pattern SHA256SUMS
cmp "$work/SHA256SUMS" "$work/download/SHA256SUMS"
(cd "$work/download"; sha256sum --strict -c SHA256SUMS; test "$(wc -c < "$rom")" -eq 16777216; unzip -tq "$zip")
echo "Exact full RC36C cartridge and source staged and redownload-verified."
gh release view "$tag" --repo "$repo" --json url,isDraft,targetCommitish,assets
echo "Draft is not native acceptance. Pin final release-record commit and publish only after required acceptance/provenance gates."
