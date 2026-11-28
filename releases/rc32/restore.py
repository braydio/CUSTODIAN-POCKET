"""Restore RC32 from the exact RC31 source ZIP.
Usage: python restore.py CUSTODIAN-GBA-v1.0.0-rc31-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "ab502ccd07e0af7dac84ea550e61cd461cdcf1650408e3d380df375ed3d89d53", "Wrong RC31 baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "a52be03b664ed7f63f43b1acfce6740c61d58b0d94d23e7f638e39ea3a18e175", "Damaged delta"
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
print("RC32 restored. Expected built ROM SHA-256: ab6d042f59218bd836cc12827596160de09b107fca879314309baa0a94751c0b")
