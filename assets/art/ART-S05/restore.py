"""Restore 89 ART-S05 textual files to a new directory.
Usage: python restore.py new-directory
Original binary GLBs and previews remain in the delivered ZIP.
"""
import base64, hashlib, json, lzma, sys
from pathlib import Path
out = Path(sys.argv[1]).resolve()
assert not out.exists(), "Choose a new directory"
blob = base64.b64decode(Path(__file__).with_name("source-bundle.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest() == "453b2fe44d7900017df4ac682ae08fda28cba189d0409cc938610c285f872891"
files = json.loads(lzma.decompress(blob))
assert len(files) == 89
for name, content in files.items():
    p = out / name
    assert p.resolve().is_relative_to(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
for name in ("assets", "previews"):
    (out / name).mkdir(exist_ok=True)
print("Restored ART-S05 source. See README.md for rebuild and capture instructions.")
