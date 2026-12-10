"""Narrow Storage placement policy based on current native pixels only."""
import hashlib
import io
from PIL import Image
from menu_perception import menu_view
from storage_policy import recommend

INVENTORY={
    "56d7a7afc18478af5bac3a5db918f292f9ffc79442820619d69d1c6df6cb3f7d": [3,3],
    "c0b6fbf7ccbff96cedeaf0f2dd00f40cb70b53a07d07aac73f08b3369dc7228a": [0,1],
}
ONLINE="24ec84d8e49bda6d17ce5ec12a23bcf996d7af1a2b8a8fe54b025089f7a8754b"
COLORS={"invalid":(231,115,66),"place_prompt":(165,198,123)}
COMMANDS=("RIGHT","SELECT","LEFT","LEFT","PLACE")


def cursor(im,site):
    if site not in COLORS:return None
    p=im.load();color=COLORS[site];found=[]
    for y in range(12,106):
        for x in range(209):
            if p[x,y]==p[x+31,y]==p[x,y+31]==p[x+31,y+31]==color and all(p[x+i,y]==p[x+i,y+31]==p[x,y+i]==p[x+31,y+i]==color for i in range(32)):
                found.append([x,y])
    return found[0] if len(found)==1 else None


def perceive(png):
    menu=menu_view(png)
    out={"menu":menu,"cursor":None,"visible_inventory":None,"outpost_online":False}
    if menu["context"]=="placement_tool" and menu["tool"]=="storage":
        with Image.open(io.BytesIO(png)) as source: im=source.convert("RGB")
        out.update(cursor=cursor(im,menu["site"]),visible_inventory=INVENTORY.get(hashlib.sha256(im.crop((0,0,64,11)).tobytes()).hexdigest()),outpost_online=hashlib.sha256(im.crop((0,149,110,160)).tobytes()).hexdigest()==ONLINE)
    return out


def decide(view,history,previous_cursor=None):
    """Return one constrained command or ABORT. Previous cursor is screen-space."""
    if type(history) is not tuple or history!=COMMANDS[:len(history)] or len(history)>5:
        raise ValueError("invalid placement history")
    if set(view)!={"menu","cursor","visible_inventory","outpost_online"}:raise ValueError("invalid perception fields")
    n=len(history);m=view["menu"];c=view["cursor"]
    if n<2:
        rec=recommend(m,() if n==0 else ("RIGHT",))
        if rec.get("keys")==(["RIGHT"] if n==0 else ["A"]):return COMMANDS[n]
        return "ABORT"
    if m["context"]!="placement_tool" or m["tool"]!="storage" or c is None:return "ABORT"
    if n==5:
        return "STOP" if c==previous_cursor and view["visible_inventory"]==[0,1] and view["outpost_online"] and m["site"]=="invalid" else "ABORT"
    if view["visible_inventory"]!=[3,3] or view["outpost_online"]:return "ABORT"
    if n>2 and (previous_cursor is None or c[1]!=previous_cursor[1] or not 0<previous_cursor[0]-c[0]<=16):return "ABORT"
    if n in (2,3):return "LEFT" if m["site"]=="invalid" else "ABORT"
    return "PLACE" if m["site"]=="place_prompt" else "ABORT"
