"""Restore the RC29 source changes against the exact RC28 source ZIP.

Usage: python restore.py CUSTODIAN-GBA-v1.0.0-rc28-source.zip new-output-directory
Then cd new-output-directory/rc28; python build.py --packed
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path

baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "773d01dc9a3c4e91183f63c0ed6808faadb03b3f3afe80ebc1560e0900e0c9b5", "Wrong RC28 baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "1241d2568e00d6717f5379d5781a5482849a4020b9d026bd9810029d7cc7d11d", "Damaged delta"
changes = json.loads(lzma.decompress(blob))
with zipfile.ZipFile(baseline) as z:
    z.extractall(output)
root = output / "rc28"
for name, edits in changes.items():
    p = root / name
    old = p.read_bytes() if p.exists() else b""
    for offset, deleted, added in reversed(edits):
        old = old[:offset] + added.encode("utf-8") + old[offset+deleted:]
    p.write_bytes(old)
print("RC29 source restored. Expected built ROM SHA-256: 87b71b2654e096184ebaf1ddc95db7103e1c6ab5d65e5191b1c9e5b081579ac2")
