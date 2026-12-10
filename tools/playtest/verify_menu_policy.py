"""Offline screen/policy fixture checks. No execution of recommended input."""
import argparse
import collections
import hashlib
import io
import json
from pathlib import Path
import zipfile
from PIL import Image, PngImagePlugin
from verify_perception import CASES, require
from menu_perception import menu_view
from storage_policy import recommend


def verify(root):
    results=[]; images=0; metadata=0; selected={}
    for case,name,expected,prefixes,count in CASES:
        raw=(root/name).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==expected,"archive hash: "+case)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            require(z.testzip() is None,"ZIP integrity: "+case)
            lanes=[]
            for prefix in prefixes:
                names=sorted(n for n in z.namelist() if n.startswith(prefix+"/") and n.endswith(".png"))
                require(len(names)==count,"checkpoint count: "+prefix)
                lane={n.rsplit("/",1)[1]:menu_view(z.read(n)) for n in names}
                images+=len(lane);lanes.append(lane)
            require(lanes[0]==lanes[1]==lanes[2],"menu projection divergence")
            a=lanes[1]
            for n,v in a.items():
                with Image.open(io.BytesIO(z.read(prefixes[1]+"/"+n))) as im:
                    b=io.BytesIO();info=PngImagePlugin.PngInfo();info.add_text("context","irrelevant metadata")
                    im.convert("RGB").save(b,format="PNG",pnginfo=info)
                require(menu_view(b.getvalue())==v,"metadata changed menu projection")
                metadata+=1
        payload=(json.dumps(a,sort_keys=True,separators=(",",":"))+"\n").encode()
        results.append(dict(case=case,contexts=dict(sorted(collections.Counter(v["context"] for v in a.values()).items())),projection_sha256=hashlib.sha256(payload).hexdigest()))
        if case in ("economy","transfer"):
            get=lambda suffix:next(v for n,v in a.items() if n.endswith("_"+suffix+".png"))
            start=get("reopen_for_storage_release");highlight=get("storage_item_release");tool=get("select_storage_release")
            require(recommend(start)["keys"]==["RIGHT"],"navigation recommendation")
            require(recommend(start,("RIGHT",))["status"]=="WAIT","no repeated navigation")
            require(recommend(highlight,("RIGHT",))["keys"]==["A"],"selection recommendation")
            require(recommend(highlight,("RIGHT","A"))["status"]=="WAIT","no repeated selection")
            require(recommend(tool,("RIGHT","A"))["status"]=="SELECTED" and recommend(tool,("RIGHT","A"))["keys"]==[],"tool confirmation")
            selected[case]=[start,highlight,tool]
        if case=="transfer":
            v=a["057_open_belt_catalogue.png"]
            require(v["highlight"]=="storage" and v["readiness"]=="need_materials" and recommend(v)["status"]=="WAIT","unaffordable storage gate")
    raw=(root/"PT2A2-first-native-failure.zip").read_bytes()
    require(hashlib.sha256(raw).hexdigest()=="385449949596cb78870a4fe0e3ec99ae079641664666155cc32667875e0fc498","negative archive identity")
    negative=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None,"negative ZIP integrity")
        for n in ("037_reopen_for_storage_release.png","039_storage_item_release.png","041_select_storage_release.png","047_place_storage_release.png"):
            v=menu_view(z.read("core-control/"+n));r=recommend(v,("RIGHT","A"))
            require(r["status"]=="WAIT" and r["keys"]==[],"false confirmation on failed selection")
            negative.append(dict(checkpoint=n,view=v,status=r["status"]))
    return dict(status="MENU_POLICY_FIXTURES_VALID",images_processed=images,metadata_isolation_cases=metadata,matched_lane_projections=True,cases=results,successful_selection_lanes=sorted(selected),negative_checkpoints=negative,unaffordable_refusal=True,scope="offline recommendations only; no input execution or placement")


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);a=p.parse_args()
    try: print(json.dumps(verify(a.root),indent=2,sort_keys=True))
    except (OSError,ValueError,KeyError,StopIteration,zipfile.BadZipFile) as exc:
        print("REFUSED: "+str(exc));return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
