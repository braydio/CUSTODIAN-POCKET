"""Restore RC33C from exact RC33B source ZIP.
Usage: python restore.py CUSTODIAN-GBA-v1.0.0-rc33b-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "b7af78531c81e3fbbd285f712c048057a507b74ca415fc500cf94750a670bac7", "Wrong RC33B baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "a4f845c4d6de993081a45b2ed8c3571f005399bc005711ebc2956d442a0b468a", "Damaged delta"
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
print("RC33C restored. Expected ROM SHA-256: 7583a4b8aceb6cea2ab9995037fdcc30415815a3f7126ddddb03fdc86dce9164")
