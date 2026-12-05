import base64,hashlib,json,lzma,sys,zipfile
from pathlib import Path
baseline,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert not out.exists()
assert sha(baseline.read_bytes())=="815cfe20056f8a7ae723c65fa2450731455f716d31c8ff7b62a0114baddd4212"
blob=base64.b64decode(Path(__file__).with_name("delta.json.xz.b64").read_text())
assert sha(blob)=="1fcbf55839e94a75f6bc379226a10c6fa6665e08c94c23a9ac4a0bfa6fe83b94"
with zipfile.ZipFile(baseline) as z:z.extractall(out)
for name,edits in json.loads(lzma.decompress(blob)).items():
 p=out/"rc28"/name
 b=p.read_bytes() if p.exists() else b""
 for i,n,s in reversed(edits):b=b[:i]+s.encode()+b[i+n:]
 p.write_bytes(b)
print("Run python build.py --packed in rc28; expected ROM SHA256 8a277f94e786613aee84e892adbe7c0617983c262fa53b1c38f5bb17689a9377")
