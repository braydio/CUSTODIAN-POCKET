import base64,hashlib,json,lzma,sys,zipfile
from pathlib import Path
parent,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert not out.exists()
assert sha(parent.read_bytes())=="7f2bdc5ad8a21feea90e425a0e94d4e3642efbfc375052b7dfed2f1c66f059bd"
blob=base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob)=="a36a78f638156b17a0a90b8a64cc7d24325f6ddab3d2a9d154f4c5549977891d"
with zipfile.ZipFile(parent) as z:z.extractall(out)
for name,edits in json.loads(lzma.decompress(blob)).items():
 p=out/"rc28"/name
 b=p.read_bytes() if p.exists() else b""
 for i,n,s in reversed(edits):b=b[:i]+s.encode()+b[i+n:]
 p.write_bytes(b)
print("Build with python build.py --packed in rc28. Expected ROM SHA256 672ba2c83e290ae39632fe151d792ea64c0cef7b0322cb702369dad8d854ce6b")
