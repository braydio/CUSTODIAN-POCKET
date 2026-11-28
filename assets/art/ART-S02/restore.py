"""Restore ART-S02 textual source. Usage: python restore.py new-directory
Then run python source/generate_s02.py --preview in that directory.
See README.md. GLBs are regenerated; byte equality across environments is not guaranteed.
"""
import base64, hashlib, json, lzma, sys
from pathlib import Path
out = Path(sys.argv[1])
assert not out.exists(), "Choose a new directory"
blob = base64.b64decode(Path(__file__).with_name("source-bundle.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest() == "9a16ec528e892d4eba8dd68e280314e57a135299f14c40d5729eba1ec4bdfd91"
files = json.loads(lzma.decompress(blob))
assert len(files) == 27
for name, content in files.items():
    p = out / name
    assert p.resolve().is_relative_to(out.resolve())
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
for name in ("assets", "previews"):
    (out / name).mkdir(exist_ok=True)
print("Restored 27 textual files. See README.md.")
