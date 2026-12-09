"""Restore RC35C.1 from exact RC35C archive; usage: python restore.py parent.zip new_dir."""
import sys, pathlib, zipfile, hashlib, lzma, json, base64
parent=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=="8d9457c3b24ba2e78c0aeaac90b5d9a807a14d1b989552dc8448e4833a172883"
blob=base64.b64decode(pathlib.Path(__file__).with_name("delta.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest()=="e2803be98f94cb0dd6190a067a147faddae2af07a713779db682fcffc0ef691e"
out.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(parent) as z: z.extractall(out)
root=out/"rc28"
for name,edits in json.loads(lzma.decompress(blob)).items():
    p=root/name; data=p.read_bytes() if p.exists() else b""
    for off,n,t in reversed(edits): data=data[:off]+t.encode()+data[off+n:]
    p.write_bytes(data)
print("Run python build.py --packed in",root)
print("Expected ROM SHA256: 6e41b500a2376c7a1581db863c25c736f2bf5ca0268d5d77d863292c7357747a")
