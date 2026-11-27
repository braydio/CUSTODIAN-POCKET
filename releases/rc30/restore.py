"""Restore RC30 from the exact RC29 source ZIP. Usage:
python restore.py CUSTODIAN-GBA-v1.0.0-rc29-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "eb0a4744a799bb3387c33c9b3fe0f7e35883771fa11f7302836b2f4b3b41c71b", "Wrong RC29 archive"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "3d8028bfb3937d11b9238b3cc6cb537714fd93b795ced614d6a3690055da8487", "Damaged delta"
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
print("RC30 source restored. Build and compare ROM SHA-256: bf6739398e1330a346380c0dcdcff36c28923077410e9bc0858d53c9d7c71c14")
