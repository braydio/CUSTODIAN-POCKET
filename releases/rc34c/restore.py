"""Restore RC34C textual source from the exact RC34B source ZIP.
python restore.py CUSTODIAN-GBA-v1.0.0-rc34b-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
The new preview PNGs can be regenerated with test_rc34c.py.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "4d8c7686d50e4b1dda206885ad90a4972dc28a9c41e0503f6a55158c0e03e426", "Wrong RC34B baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "b555729cb20085bc3fbf61fb2a469147c1e8d076f075585e7e3174209651ab70", "Damaged delta"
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
print("RC34C restored. Expected ROM SHA-256: 199e3f375fb6f4b9009a163759d8e2464c961cf8dfc920ae4991e0deedc303d9")
