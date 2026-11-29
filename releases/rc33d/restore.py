"""Reconstruct RC33D from exact RC33C source archive.
python restore.py CUSTODIAN-GBA-v1.0.0-rc33c-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "148feed6ef1bc304b7c8ece25d20568bb2975355bb9da10c58b26bcf20983498", "Wrong baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "35d8643d7b9b97571d625b4089ae80128fa48d49d33b671002a46e8eb9eb5c7d", "Damaged delta"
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
print("RC33D reconstructed. Expected ROM SHA-256: 4265e6a6550905bbfd9b910d67ecc4e1d18fc4c524fa7400319e165ab7f22bb5")
