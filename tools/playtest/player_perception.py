"""PT2C.1: RC35E screen-only feature recognition, independent of diagnostic data."""
import hashlib
import io
import json
import argparse
from pathlib import Path

from PIL import Image

SIZE=(240,160)
MAX_PNG=1024*1024
BG=(16,33,41)
EMPTY=(8,16,24)
CYAN=(115,198,206)
GOLD=(214,173,99)
WARN=(247,123,90)
MUTED=(165,189,181)
HEART=(0,0,816,2040,2040,1008,480,192,0,0,0,0)
STA=(0,474864,559112,559112,1017968,559232,559232,559224,0)
HEADERS={
    "5cac1af8437e22250b7c79fb6cce4c7e28a1327b98e0521079d55f44a070f8b2":"title_header",
    "bee181ee13a3bc74ce890d1630273240e56100be9d9dbcb4e91cb004c0cad5dc":"confirmation_header",
}
UNKNOWN=("exact_health","exact_stamina","world_position","simulation_tick","inventory_amounts",
         "power_allocation","structure_buffers","hostile_positions","hostile_health","raid_state","menu_selection")


def glyph_matches(im,box,pattern,colors):
    x,y,w,h=box
    pixels=im.load()
    for color in colors:
        if all(pixels[x+i,y+j]==(color if (bits>>i)&1 else BG)
               for j,bits in enumerate(pattern) for i in range(w)):
            return True
    return False


def meter(im,box,colors):
    x,y,w,h=box
    pixels=im.load()
    row=[pixels[x+i,y] for i in range(w)]
    if any(pixels[x+i,y+j]!=row[i] for i in range(w) for j in range(h)):
        return {"availability":"unknown","filled_px":None,"width_px":w}
    for color in colors:
        fill=next((i for i,v in enumerate(row) if v!=color),w)
        if row==[color]*fill+[EMPTY]*(w-fill):
            return {"availability":"visible","filled_px":fill,"width_px":w}
    return {"availability":"unknown","filled_px":None,"width_px":w}


def perceive(png):
    """Only a single native PNG byte string enters; no timestamps, paths or sidecars."""
    if type(png) is not bytes or not 0<len(png)<=MAX_PNG:
        raise ValueError("expected bounded PNG bytes")
    with Image.open(io.BytesIO(png)) as source:
        if source.format!="PNG" or source.size!=SIZE or getattr(source,"n_frames",1)!=1:
            raise ValueError("expected single 240x160 PNG")
        source.load()
        im=source.convert("RGB")
    header=hashlib.sha256(im.crop((0,0,240,22)).tobytes()).hexdigest()
    context=HEADERS.get(header,"unknown")
    hp={"availability":"unknown","filled_px":None,"width_px":42}
    stamina={"availability":"unknown","filled_px":None,"width_px":36}
    if context=="unknown" and glyph_matches(im,(4,14,18,12),HEART,(CYAN,WARN)) and glyph_matches(im,(4,28,24,9),STA,(MUTED,)):
        context="hud_visible"
        hp=meter(im,(22,18,42,4),(CYAN,WARN))
        stamina=meter(im,(28,31,36,3),(GOLD,WARN))
    return {"perception_version":1,"access":"screen_features_only","screen_context":context,
            "health_meter":hp,"stamina_meter":stamina,"unknown_features":list(UNKNOWN)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("png",type=Path);a=p.parse_args()
    try:
        with a.png.open("rb") as f: data=f.read(MAX_PNG+1)
        print(json.dumps(perceive(data),sort_keys=True))
    except (OSError,ValueError) as exc:
        print("REFUSED: "+str(exc));return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
