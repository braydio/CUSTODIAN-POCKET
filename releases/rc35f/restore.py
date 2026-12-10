"""Restore RC35F from exact RC35E ZIP: python restore.py parent.zip new_dir."""
import sys,pathlib,zipfile,hashlib,lzma,json,base64
parent=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=="d10524754599d896e618ad85a40118bb1e01963b57a7711c85736c4a651fd51e"
blob=base64.b64decode(pathlib.Path(__file__).with_name("delta.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest()=="16e02d8a5745edecca760ac340d63ec55a7c48392396fdd0a2c94c0398002228"
out.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(parent) as z:z.extractall(out)
root=out/"rc28"
for name,edits in json.loads(lzma.decompress(blob)).items():
    p=root/name;data=p.read_bytes() if p.exists() else b""
    for off,n,t in reversed(edits):data=data[:off]+t.encode()+data[off+n:]
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(data)
print("Run python build.py --packed in",root)
print("Expected ROM SHA256: faefa33fcb1a9738376253706aaf786d78212c141653bcec97169c0308274780")
