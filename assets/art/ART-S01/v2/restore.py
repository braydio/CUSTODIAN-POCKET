"""Restore exact ART-S01 v2 textual files from the repository backup.
Usage: python restore.py new-output-directory
Then run python source/generate_v2.py --preview (VTK/Pillow optional);
python tools/build_scenes.py generates scenes from the preserved template.
GLBs and preview images are regenerated, not byte-identity guaranteed across tool versions.
The original complete binary kit ZIP is distributed in chat.
"""
import base64, hashlib, json, lzma, sys
from pathlib import Path
out = Path(sys.argv[1])
assert not out.exists(), "Choose a new output directory"
blob = base64.b64decode(Path(__file__).with_name("source-bundle.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest() == "ec24227de48838fdbdd0061a314cecc2f94e25c76ea9fae24b18cd9664560234", "Corrupt source bundle"
files = json.loads(lzma.decompress(blob))
assert len(files) == 25
for name, content in files.items():
    p = out / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
for name in ("assets", "previews"):
    (out / name).mkdir(exist_ok=True)
print("Restored 25 textual files. See README.md for capture and rebuild workflow.")
