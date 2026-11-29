"""Restore the lab's textual source only; original FBX/GLB assets and GIFs are in the delivered ZIP.
Usage: python restore.py new-directory
"""
import base64, hashlib, json, lzma, sys
from pathlib import Path
out = Path(sys.argv[1])
assert not out.exists(), "Choose a new directory"
blob = base64.b64decode(Path(__file__).with_name("source-bundle.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest() == "4cdfd1d039033b65593e312c46b3abb7bd7b58a5dfa4a8bdbfbe5f456df2dac3"
files = json.loads(lzma.decompress(blob))
assert len(files) == 18
for name, content in files.items():
    p = out / name
    assert p.resolve().is_relative_to(out.resolve())
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
print("Restored 18 textual files. Supply original binary assets from the kit before running.")
