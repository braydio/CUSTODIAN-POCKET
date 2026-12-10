"""Restore RC35E from the exact RC35D.1 ZIP: python restore.py parent.zip new_dir."""
import sys,pathlib,zipfile,hashlib,lzma,json,base64
parent=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=="895fe05665d649b73fc041fc5c653360e873604a6cbf368d0a57a69ec9729e35"
blob=base64.b64decode(pathlib.Path(__file__).with_name("delta.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest()=="8d40f37a055b1a77e27dd723558f229fc81fc26e8dc3402230a4f837a947944f"
out.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(parent) as z:z.extractall(out)
root=out/"rc28"
for name,edits in json.loads(lzma.decompress(blob)).items():
    p=root/name;data=p.read_bytes() if p.exists() else b""
    for off,n,t in reversed(edits):data=data[:off]+t.encode()+data[off+n:]
    p.write_bytes(data)
print("Run python build.py --packed in",root)
print("Expected ROM SHA256: 1c4a001cb522c4e29c2fd6d3e4c14b6b1eb135b1c142b7c0357ddb952f7958d1")
