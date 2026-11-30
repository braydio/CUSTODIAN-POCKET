"""Restore RC34C.1 textual source from the exact RC34C source ZIP.
python restore.py CUSTODIAN-GBA-v1.0.0-rc34c-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
The new preview PNG can be regenerated with test_rc34c1.py.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "231fec844cc7f51e7e7d6e59ae414173cadd70dded737805f28f59229ca39539", "Wrong RC34C baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "1792ea2bfe7f31eaecb654792597923a797055ee9bddc855f4cc063226a2ed16", "Damaged delta"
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
print("RC34C.1 restored. Expected ROM SHA-256: a7102ac02198bb9f20e34752a8bd80d0280f3a85e15810a06652c89332497316")
