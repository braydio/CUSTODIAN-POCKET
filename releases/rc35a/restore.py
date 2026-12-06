import base64,hashlib,json,lzma,sys,zipfile
from pathlib import Path
baseline,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert not out.exists()
assert sha(baseline.read_bytes())=="624cef272b7396c07b2a96340908d284706bc109816147deb8aa1eeffdc91522"
blob=base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob)=="9a718f93f4b2dbd5d0a2c2463e5207e6b3fe34e434c67e460f55bbfa03551449"
with zipfile.ZipFile(baseline) as z:z.extractall(out)
for name,edits in json.loads(lzma.decompress(blob)).items():
 p=out/"rc28"/name
 b=p.read_bytes() if p.exists() else b""
 for i,n,s in reversed(edits):b=b[:i]+s.encode()+b[i+n:]
 p.write_bytes(b)
print("Build with python build.py --packed in rc28; expected ROM SHA256 a089cce321bdc742df4debfd00d635b7eba4286f55befc770fc790cf16f73b2f")
