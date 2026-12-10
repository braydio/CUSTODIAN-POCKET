"""PT3A.3: extend the accepted visual solar bootstrap to a powered extractor."""
import hashlib
import io
from PIL import Image
import bootstrap_policy as b
from menu_perception import menu_view,REGIONS
from placement_policy import cursor

COMMANDS=b.COMMANDS+("REOPEN_POWER","BELTS","FACTORY","SELECT_EXTRACTOR","LEFT","LEFT","PLACE_EXTRACTOR")


def perceive(png):
    solar=b.perceive(png);menu=menu_view(png)
    with Image.open(io.BytesIO(png)) as source:im=source.convert("RGB")
    def h(box):return hashlib.sha256(im.crop(box).tobytes()).hexdigest()
    belts=h((97,25,141,36))=="ad9e7da60ecdf84c02e5678cd455a8a3b2573376bb76cb5bb751f4e5db5f663a" and h((5,52,118,66))=="f183a951d15a110740bea8b3d4b7e3c1cea7fe032d5f33a1b9e2ab1abdb29d0d"
    return dict(solar=solar,menu=menu,belts_north=belts,cursor=cursor(im,menu["site"]) if menu["tool"]=="extractor" else None,inventory_3_3=h((0,0,64,11))=="56d7a7afc18478af5bac3a5db918f292f9ffc79442820619d69d1c6df6cb3f7d",power_2_4=h((190,0,240,11))=="4f12a5f456dcc229f4a72931a624ee372f0eb44ec9440ba85d74421372ac95b4")


def decide(v,history,previous):
    n=len(history)
    if type(history) is not tuple or history!=COMMANDS[:n] or n>len(COMMANDS):raise ValueError("invalid extractor history")
    if n<=8:
        cmd=b.decide(v["solar"],history,previous["solar"] if previous else None)
        return "REOPEN_POWER" if n==8 and cmd=="STOP" else cmd
    m=v["menu"];sol=v["solar"]
    if n==9:
        return "BELTS" if sol["context"]=="catalogue" and sol["power_category"]=="power" and sol["item"]=="solar" and sol["ready"] else "ABORT"
    if n==10:
        return "FACTORY" if m["context"]=="catalogue" and v["belts_north"] and sol["ready"] else "ABORT"
    if n==11:
        return "SELECT_EXTRACTOR" if m["context"]=="catalogue" and m["category"]=="factory" and m["highlight"]=="extractor" and m["readiness"]=="ready" else "ABORT"
    c=v["cursor"]
    if m["context"]!="placement_tool" or m["tool"]!="extractor" or c is None:return "ABORT"
    if n>=13:
        p=previous["cursor"] if previous else None
        if p is None or c[1]!=p[1]:return "ABORT"
        if n in (13,14) and not 0<p[0]-c[0]<=16:return "ABORT"
        if n==15 and p!=c:return "ABORT"
    if n==15:
        return "STOP" if m["site"]=="invalid" and v["inventory_3_3"] and v["power_2_4"] else "ABORT"
    if sol["inventory"]!="8/6" or sol["power"]!="0/4":return "ABORT"
    if n in (12,13):return "LEFT" if m["site"]=="invalid" else "ABORT"
    return "PLACE_EXTRACTOR" if m["site"]=="place_prompt" else "ABORT"
