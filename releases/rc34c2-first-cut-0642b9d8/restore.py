"""Restore the first-cut variant from exact RC34C.1 source ZIP.
Usage: python restore.py baseline.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists()
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "13f051c068b94976e1e058399798766ced80587b01a88c165e5d0d8c2a558b8a"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "0e9240765df8d23e36746a44f31158b1d377c85c21bb2e7b9942db6362c5ff7c"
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
print("Expected ROM SHA-256: 0642b9d8faaec5ce6bf4e46b85201d064768f3185628ecf15286f13a4623279c")
