"""Restore RC31 from the exact RC30 source ZIP.
Usage: python restore.py CUSTODIAN-GBA-v1.0.0-rc30-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "b56bf59245b14be03358660b3a2795ad76277e1fe2f0af4587907a3fd45be69f", "Wrong RC30 archive"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "f9a9dd3070f02bce883fa1825f11869950adebd24b8a23e9f9fe96dd0c7d1ff2", "Damaged delta"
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
print("RC31 restored. Expected built ROM SHA-256: 686aac5dd97faeb782660adba792230f1c311405e126dbddcdb19e47f6e2d907")
