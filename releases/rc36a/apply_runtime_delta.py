#!/usr/bin/env python3
"""Apply exact RC36A runtime delta to extracted, untouched RC35F.1 archive root (contains rc28/).
Reproduces build inputs, not the complete standalone source ZIP or new test/docs files."""
import base64, hashlib, json, pathlib, sys, zlib
root = pathlib.Path(sys.argv[1]).resolve()
delta = pathlib.Path(__file__).with_name("runtime-delta.json.zlib.b64")
payload = delta.read_bytes()
assert hashlib.sha256(payload).hexdigest() == "542af1235673c650cbb6c0a0572051f76ba7108e2122f2401b03be7d4cd53f11"
items = json.loads(zlib.decompress(base64.b64decode(payload)))
pending = []
for name, (before, after, edits) in items.items():
    path = root / name
    raw = path.read_bytes() if path.exists() else b""
    assert hashlib.sha256(raw).hexdigest() == before, name
    txt = raw.decode("utf-8")
    for start, count, replacement in reversed(edits):
        txt = txt[:start] + replacement + txt[start+count:]
    data = txt.encode("utf-8")
    assert hashlib.sha256(data).hexdigest() == after, name
    pending.append((path, data))
for path, data in pending:
    path.write_bytes(data)
print("Verified and applied", len(pending), "runtime files")
