"""Restore RC34C.2 textual source from exact RC34C.1 archive.
python restore.py CUSTODIAN-GBA-v1.0.0-rc34c1-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
New preview PNG can be regenerated with test_rc34c2.py.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "13f051c068b94976e1e058399798766ced80587b01a88c165e5d0d8c2a558b8a", "Wrong baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "fdf75c809e5ee5df869575ff1d7091c2360419c4b34558447783a6bbcd1a120b", "Damaged delta"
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
print("RC34C.2 restored. Expected ROM SHA-256: 6fabb438bfdf5d414313a26fb52e35ba2f326862f992025f3ba8c06d388201eb")
