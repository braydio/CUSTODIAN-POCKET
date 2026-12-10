"""Restore RC35F.1 from exact RC35F ZIP: python restore.py parent.zip new_dir."""
import sys,pathlib,zipfile,hashlib,lzma,json,base64
parent=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=="f9cece97cbbc5916804a6e80421489aa59406ecdd43bac181bf708ecc2726707"
blob=base64.b64decode(pathlib.Path(__file__).with_name("delta.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest()=="b1a05e91716f772ff62373e78c7eae09223ee9ff33e5ccd0be63208bc70223b4"
out.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(parent) as z:z.extractall(out)
root=out/"rc28"
for name,edits in json.loads(lzma.decompress(blob)).items():
    p=root/name;data=p.read_bytes() if p.exists() else b""
    for off,n,t in reversed(edits):data=data[:off]+t.encode()+data[off+n:]
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(data)
print("Run python build.py --packed in",root)
print("Expected ROM SHA256: 6f46d13e4fd420237531d804fe810126880e3fc7a75d5e8d3f8a87044a9a1027")
