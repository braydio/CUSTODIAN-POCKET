#!/usr/bin/env python3
"""Apply exact RC36B runtime delta to the untouched extracted RC36A rc28 directory.
Reproduces runtime build inputs, not the standalone archive's new tests/docs/fixtures."""
import base64, hashlib, json, pathlib, sys, zlib
root=pathlib.Path(sys.argv[1]).resolve()
payload=pathlib.Path(__file__).with_name("runtime-delta.json.zlib.b64").read_bytes()
assert hashlib.sha256(payload).hexdigest()=="cb6d334420241528c45993c4eaa910434405fff49d8d8437b52cb74832423e17"
pending=[]
for name,(before,after,edits) in json.loads(zlib.decompress(base64.b64decode(payload))).items():
    path=root/name
    raw=path.read_bytes() if path.exists() else b""
    assert hashlib.sha256(raw).hexdigest()==before,name
    txt=raw.decode()
    for start,count,replacement in reversed(edits):
        txt=txt[:start]+replacement+txt[start+count:]
    data=txt.encode()
    assert hashlib.sha256(data).hexdigest()==after,name
    pending.append((path,data))
for path,data in pending:path.write_bytes(data)
print("Verified and applied",len(pending),"runtime files")
