"""Reconstruct RC34A textual source from the exact RC33E archive.
python restore.py CUSTODIAN-GBA-v1.0.0-rc33e-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
New preview PNG is not in the textual delta; regenerate with test_rc34a.py.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "ba8ddf824ee688c21b6e27c98442a373e174295154513d2ce809a5eb53d5e76e", "Wrong RC33E baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "ef9ef07c34b45fc1b620ef8656006192511aeb5596558885440b6befabffca4c", "Damaged delta"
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
print("RC34A restored. Expected ROM SHA-256: 3e65a3e31fd0fe477338a8ce5081f4babb02a99d9b61fd6905a6e2692dd7eebe")
