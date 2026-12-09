"""Restore RC35D.1 from the exact RC35D ZIP: python restore.py parent.zip new_dir."""
import sys,pathlib,zipfile,hashlib,lzma,json,base64
parent=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=="9e9b7becd7d0ef1ece8f9f7c5f591d6464c6518e8ec46f24ae96f469c9306ad8"
blob=base64.b64decode(pathlib.Path(__file__).with_name("delta.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest()=="d5d6c4348f76a143513e2b0727a980557dc569bca650481a295c6aa37b953d90"
out.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(parent) as z:z.extractall(out)
root=out/"rc28"
for name,edits in json.loads(lzma.decompress(blob)).items():
    p=root/name;data=p.read_bytes() if p.exists() else b""
    for off,n,t in reversed(edits):data=data[:off]+t.encode()+data[off+n:]
    p.write_bytes(data)
print("Run python build.py --packed in",root)
print("Expected ROM SHA256: 1a39cfb9d73a08cf3f74765eebc12b64a03b86bbab2d5c880e35f6357017a513")
