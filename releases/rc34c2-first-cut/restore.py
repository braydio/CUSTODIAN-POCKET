"""Restore first-cut variant from RC34C.1, not canonical RC34C.2.
python restore.py CUSTODIAN-GBA-v1.0.0-rc34c1-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "13f051c068b94976e1e058399798766ced80587b01a88c165e5d0d8c2a558b8a", "Wrong baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "d9f4e3fe24ddeb871db93958fa4313988476c850b1612ddc51a10908c9c27449", "Damaged delta"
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
print("First cut restored. Expected ROM SHA-256: bd989cab5a3ebb107844197b0c84f98f91922673aa4111a8e0d23cf3c168c7e5")
