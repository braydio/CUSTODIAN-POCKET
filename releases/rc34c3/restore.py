"""Reconstruct RC34C.3 from exact RC34C.1 archive plus two verified deltas.
python restore.py CUSTODIAN-GBA-v1.0.0-rc34c1-source.zip new-output-directory
Run from a checkout containing both releases/rc34c2 and releases/rc34c3.
Then cd new-output-directory/rc28 && python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "13f051c068b94976e1e058399798766ced80587b01a88c165e5d0d8c2a558b8a", "Wrong RC34C.1 archive"
here = Path(__file__).resolve().parent
deltas = [(here.parent/"rc34c2"/"delta.json.xz.b64", "fdf75c809e5ee5df869575ff1d7091c2360419c4b34558447783a6bbcd1a120b"), (here/"delta.json.xz.b64", "ad17243af6c94c8a386b199f4d7aa81a3a7882a86125724f2b24682735d1d977")]
with zipfile.ZipFile(baseline) as z:
    z.extractall(output)
root = output/"rc28"
for path, expected in deltas:
    blob = base64.b64decode(path.read_text())
    assert sha(blob) == expected, f"Damaged delta: {path}"
    for name, edits in json.loads(lzma.decompress(blob)).items():
        p = root/name
        old = p.read_bytes() if p.exists() else b""
        for offset, deleted, added in reversed(edits):
            old = old[:offset] + added.encode("utf-8") + old[offset+deleted:]
        p.write_bytes(old)
print("RC34C.3 restored. Expected ROM SHA-256: 0804537776459eaf1e440e4c6bb31e01bd9d8cab6fcae877a03f47232de25085")
