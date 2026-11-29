"""Restore RC33B from exact RC33A source ZIP.
Usage: python restore.py CUSTODIAN-GBA-v1.0.0-rc33a-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "562d53e5a9aaff278175e903d8f8652ef7387f224fa46eb5d22a4b53da4c3b01", "Wrong RC33A baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "89c812675a3e9ad04ac67ddaabc7b3e194fdde2b614eb54389af5884e01451db", "Damaged delta"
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
print("RC33B restored. Expected ROM SHA-256: abe857b494e5d089001476b2ae8a88ffe632912feac0be1755a4a418196a4255")
