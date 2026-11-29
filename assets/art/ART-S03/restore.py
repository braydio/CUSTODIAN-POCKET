"""Restore ART-S03 textual files to a new directory; original binary masters and previews are in the distributed ZIP.
Usage: python restore.py new-directory
Then run python source/generate_s03.py --preview and python tools/build_scenes.py.
Regenerated binary equality is not guaranteed across dependency versions.
"""
import base64, hashlib, json, lzma, sys
from pathlib import Path
out = Path(sys.argv[1]).resolve()
assert not out.exists(), "Choose a new directory"
blob = base64.b64decode(Path(__file__).with_name("source-bundle.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest() == "aa7e2f40d7fd2f8a137556807bca730b78c68cbb846a7750a2aea3cc98b00bbd"
files = json.loads(lzma.decompress(blob))
assert len(files) == 61
for name, content in files.items():
    p = out / name
    assert p.resolve().is_relative_to(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
for name in ("assets", "previews"):
    (out / name).mkdir(exist_ok=True)
print("Restored 61 textual files. See README.md for capture and rebuild workflow.")
