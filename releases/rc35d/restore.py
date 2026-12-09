"""Restore exact RC35D source from RC35C.1; usage: python restore.py parent.zip new_dir."""
import sys, pathlib, zipfile, hashlib, lzma, json, base64
parent=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
assert hashlib.sha256(parent.read_bytes()).hexdigest()=="ca36c082bcf7a793166611d3f82251944ad09ebc61d89463c1d246a9307bd78a"
blob=base64.b64decode(pathlib.Path(__file__).with_name("delta.json.xz.b64").read_text())
assert hashlib.sha256(blob).hexdigest()=="9b98f9da8906a439768bb1e6ee226e5939e8c3043b98742bce630cd82ba959eb"
out.mkdir(parents=True,exist_ok=False)
with zipfile.ZipFile(parent) as z: z.extractall(out)
root=out/"rc28"
for name,edits in json.loads(lzma.decompress(blob)).items():
    p=root/name; data=p.read_bytes() if p.exists() else b""
    for off,n,t in reversed(edits): data=data[:off]+t.encode()+data[off+n:]
    p.write_bytes(data)
print("Run python build.py --packed in",root)
print("Expected ROM SHA256: 168a77da5b4ef2a5dec965e54eb7748aa65b84dbaa7d6a58435d9b6e94640711")
