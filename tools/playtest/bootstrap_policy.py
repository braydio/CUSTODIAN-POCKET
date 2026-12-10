"""PT3A.2: early solar bootstrap from current rendered UI and own history."""
import hashlib
import io
from PIL import Image
from player_perception import perceive as hud
from menu_perception import REGIONS
from placement_policy import cursor

COMMANDS=("APPROACH","HARVEST","OPEN","POWER","SELECT_SOLAR","UP","UP","PLACE")
SIGNATURES={
    "inventory":((0,0,64,11),{
        "d06b38060166c9244d191c0d0f4c5dc5990aa899224c2caa757841d6470fe73d":"8/8",
        "013280ba311f6f466a35739d79526fefd290d0207f5682b1a6606cb81fa48697":"12/8",
        "43068b3bbcda2920c1c1d00b3e4b2e2f2ed07dfcfaa241b62ad32aefcc9eb369":"8/6"}),
    "hint":((0,149,110,160),{
        "6fb55cb3eff948966575f673d395bbcbac534fbee698095c4ab7ba2a8240b95e":"build",
        "b8f8f757435cfdc5a5eb7779d36ea6dc62479fbd0c8f76ed4ffd068182f92f18":"salvage",
        "91fd99f2359fe179ff84ec8922bdcbe628f8d19048ff56782b0bbdf89a89b38a":"recovered"}),
    "gather":((140,149,240,160),{"cf82f6a9d897c2b026873d6cecdb8eec803addbe81a2fd1a8a09fb1cda239b30":"gather"}),
    "terrain":((5,25,50,36),{"d1e1d59ca9c6ab7eff6e3d5cfd1dd5afc460a9c65baaa9b3884669013c747e52":"terrain"}),
    "power_category":((50,25,95,36),{"5767a8196c260b4b23ab157532dc8fdcfcebdf88c942845360ef89d0eb7c66bd":"power"}),
    "item":((5,52,118,66),{
        "f58ae59c0fe843e54105f6bc5dd57611c4d5b826c540abd6cde3f3eb369a4184":"foundation",
        "1ac70bfc0f9f0d2e4a502046981c9fd94c236fb2da2c890be1050050e2f72b95":"solar"}),
    "tool":((0,138,110,148),{"136ce88806ee8023f328a826de2625233184ab299e51d297655342f4d09ab895":"solar"}),
    "power":((190,0,240,11),{
        "1219d8c58010031bc51919b60ebeee17e904a08e4a0c8a9dfca6fd3040382424":"0/0",
        "37ea60760f0d63e88ae6cc99dfcaa796fd1dca00a180f324918257518fc56214":"0/4"}),
}
RULES=(
    {"context":"world","inventory":"8/8","hint":"build","power":"0/0"},
    {"context":"world","inventory":"8/8","hint":"salvage","gather":"gather","power":"0/0"},
    {"context":"world","inventory":"12/8","hint":"recovered","power":"0/0"},
    {"context":"catalogue","terrain":"terrain","item":"foundation","ready":True},
    {"context":"catalogue","power_category":"power","item":"solar","ready":True},
    {"context":"solar_tool","inventory":"12/8","power":"0/0","site":"invalid"},
    {"context":"solar_tool","inventory":"12/8","power":"0/0","site":"invalid"},
    {"context":"solar_tool","inventory":"12/8","power":"0/0","site":"place_prompt"},
    {"context":"solar_tool","inventory":"8/6","power":"0/4","site":"invalid"},
)


def perceive(png):
    base=hud(png)
    with Image.open(io.BytesIO(png)) as source:im=source.convert("RGB")
    def h(box):return hashlib.sha256(im.crop(box).tobytes()).hexdigest()
    def match(name):box,digest=REGIONS[name];return h(box)==digest
    v={k:values.get(h(box)) for k,(box,values) in SIGNATURES.items()}
    v.update(context="unknown",site=None,cursor=None,ready=False)
    if match("catalogue"):
        v.update(context="catalogue",ready=match("ready"))
    elif base["screen_context"]=="hud_visible":
        if v["tool"]=="solar":
            site="invalid" if match("invalid") else "place_prompt" if match("place") else None
            v.update(context="solar_tool",site=site,cursor=cursor(im,site))
        elif v["hint"] in ("build","salvage","recovered"):v["context"]="world"
    return v


def decide(view,history,previous):
    n=len(history)
    if type(history) is not tuple or history!=COMMANDS[:n] or n>len(COMMANDS):raise ValueError("invalid bootstrap history")
    if any(view.get(k)!=v for k,v in RULES[n].items()):return "ABORT"
    if n>=5:
        c=view.get("cursor")
        if c is None:return "ABORT"
        if n>=6:
            p=previous.get("cursor") if previous else None
            if p is None or c[0]!=p[0]:return "ABORT"
            if n in (6,7) and not 0<p[1]-c[1]<=16:return "ABORT"
            if n==8 and c!=p:return "ABORT"
    return COMMANDS[n] if n<len(COMMANDS) else "STOP"
