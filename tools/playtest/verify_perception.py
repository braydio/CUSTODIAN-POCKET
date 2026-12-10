"""Offline PT2C.1 fixture gate. Only PNG bytes cross the perception boundary."""
import argparse
import collections
import hashlib
import io
import json
from pathlib import Path
import zipfile
from PIL import Image, PngImagePlugin
from player_perception import perceive

CASES=(
    ("movement","PT2A1-dense-telemetry-evidence.zip","014f2764debee19cfa1e34d3d1be0438e54282945b1383b4dd1bb6dbdd4ee4f7",("accepted-PT1.3-control","dense-A","dense-B"),13),
    ("economy","PT2A2-paced-economy-evidence.zip","0a7802e7f6d107f0968c39a55b370fbca159bbe3dd9df64fa3109cfb4a74f971",("core-control-C","expanded-A","expanded-B"),56),
    ("transfer","PT2A3-first-conveyor-transfer-evidence.zip","034461fef006882eb55ca36ad65c3fe0d759dea5bca6979cc5b6e43e8c1d6280",("control-C","tile-A","tile-B"),86),
    ("patrol","PT2A4-patrol-contact-evidence.zip","1e7f9f8a693215e1222d6eae05de3a13e5db9eb46811cb007959d3cb510e1e01",("control-C","patrol-A","patrol-B"),12),
)


def require(ok,msg):
    if not ok: raise ValueError(msg)


def verify(root):
    results=[]; total=0; mutations=0
    for case,name,expected,prefixes,count in CASES:
        raw=(root/name).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==expected,"archive hash mismatch: "+case)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            require(z.testzip() is None,"ZIP integrity: "+case)
            lanes=[]
            for prefix in prefixes:
                names=sorted(n for n in z.namelist() if n.startswith(prefix+"/") and n.endswith(".png"))
                require(len(names)==count,"wrong image count: "+prefix)
                lane={}
                for n in names:
                    data=z.read(n)
                    lane[n.rsplit("/",1)[-1]]=perceive(data)
                    total+=1
                lanes.append(lane)
            require(lanes[0]==lanes[1]==lanes[2],"perception mismatch across matched runs")
            a=lanes[1]
            # Inject contradictory nonpixel metadata without changing decoded pixels.
            for n in sorted(a):
                data=z.read(prefixes[1]+"/"+n)
                im=Image.open(io.BytesIO(data)).convert("RGB")
                info=PngImagePlugin.PngInfo()
                info.add_text("untrusted_context",'{"hp":0,"next_action":"A","hidden_enemy":true}')
                buf=io.BytesIO();im.save(buf,format="PNG",pnginfo=info)
                require(perceive(buf.getvalue())==a[n],"nonpixel metadata changed perception")
                mutations+=1
        require(a["000_initial.png"]["screen_context"]=="title_header","title not recognized")
        require(a["002_confirm.png"]["screen_context"]=="confirmation_header","confirmation not recognized")
        require(a["005_wait_for_world.png"]["health_meter"]["filled_px"]==42,"initial full visible meter")
        if case=="movement":
            require(a["011_held_b_heavy.png"]["stamina_meter"]["filled_px"]==25,"heavy stamina bar")
        if case=="patrol":
            require(a["011_observe_patrol_3.png"]["health_meter"]["filled_px"]==33,"final patrol health bar")
        counts=dict(sorted(collections.Counter(v["screen_context"] for v in a.values()).items()))
        data=(json.dumps(a,sort_keys=True,separators=(",",":"))+"\n").encode()
        results.append({"case":case,"checkpoints":count,"contexts":counts,"projection_sha256":hashlib.sha256(data).hexdigest()})
    return {"status":"SCREEN_PERCEPTION_FIXTURES_VALID","cases":results,"images_processed":total,
            "matched_lane_projections":True,"metadata_isolation_cases":mutations,
            "scope":"offline fixed visual features; not a general perception or fair live policy verdict"}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);a=p.parse_args()
    try: print(json.dumps(verify(a.root),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,zipfile.BadZipFile) as exc:
        print("REFUSED: "+str(exc));return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
