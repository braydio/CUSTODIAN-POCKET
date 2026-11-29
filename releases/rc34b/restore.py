"""Reconstruct RC34B textual source from exact RC34A source archive.
python restore.py CUSTODIAN-GBA-v1.0.0-rc34a-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
New preview PNG is not in the textual delta; regenerate with test_rc34b.py.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "f66c42987d826ec30e519be71e129f344bd3ef846adbcb50d90c1c7951227e71", "Wrong RC34A baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "87140c6ac2aa8ad180c4f6ee4a9b34aa96d9e6721d115dd777f9b40b6369c33e", "Damaged delta"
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
print("RC34B restored. Expected ROM SHA-256: eb3cb59ac804072cc993a2442b221d385c64fb2216574360d51d1a1aa06078c9")
