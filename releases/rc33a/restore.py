"""Restore RC33A using exact RC32 source ZIP.
python restore.py CUSTODIAN-GBA-v1.0.0-rc32-source.zip new-output-directory
Then cd new-output-directory/rc28 and python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "6ccb9bf91d60f15bd7c95a9c601d37e736b29e151a208330872b56da639d8783", "Wrong RC32 baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "9363d8e6779325478f47a1d2733cf3143b41ecd8863b87336955ff075f92a2c3", "Damaged delta"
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
print("RC33A restored. Expected built ROM SHA-256: 7d18325ba5f12a90831546b54613c5e19cdae4397127eea27667ad9365199357")
