"""Reconstruct RC33E text source from exact RC33D archive.
python restore.py CUSTODIAN-GBA-v1.0.0-rc33d-source.zip new-output-directory
Then cd new-output-directory/rc28 and run python build.py --packed.
New preview PNG is separately supplied in chat, not contained in this text delta.
"""
import base64, hashlib, json, lzma, sys, zipfile
from pathlib import Path
baseline, output = map(Path, sys.argv[1:])
assert not output.exists(), "Use a new output directory"
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(baseline.read_bytes()) == "70e39b84242558ae2342c222fa629f329d0420f946fe93339df64d3e9f223285", "Wrong RC33D baseline"
blob = base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob) == "7b4bebd39e7572ad93c7959220a816ae92ec529aeacec99b7e459035bb672f25", "Damaged delta"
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
print("RC33E source restored. Expected ROM SHA-256: f762ebd2e337dd1cc0e18436d83cb620c0f66306231ca2be54fdffc059c398f0")
