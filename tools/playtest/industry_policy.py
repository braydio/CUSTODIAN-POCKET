"""PT3A.1 fixed-route production objective; only current visible UI and own history."""
import hashlib
import io
from PIL import Image
import placement_policy as storage
from player_perception import perceive as hud
from menu_perception import REGIONS

# Small rendered UI regions, calibrated from the accepted RC35E transfer lane.
REGION_SIGNATURES={
    "inventory":((0,0,64,11),{
        "c0b6fbf7ccbff96cedeaf0f2dd00f40cb70b53a07d07aac73f08b3369dc7228a":"0/1",
        "7224bc60e6efb6f54b6c1c2830a31ef8689c291479d29fe7a5f16472bcf7b450":"4/1",
        "8aa6dab773b72f7fbeece5c6d3003c3b54376354f30e47cf40105bbe5e18b5ec":"3/1",
        "0010a52818baf6036e9610632817d0ce50fbafe559c50d24ca9c1405c96940d6":"2/1"}),
    "label":((0,138,110,148),{
        "10b32bc5ccdce6f447395e08a5e2a7ba5a5a5d84e3b0e778671624f026a8c6fa":"output_full",
        "2ea472af09a05019a93c2569cdba4fa9707467485d3ffb7d6f70120d39f3ae0e":"output_empty",
        "24c4fcb597068d0573f3b2c5dc04011ebf29d6c1c164e5a653756b7f64aaf8df":"output_one",
        "5cbeabf91fd91585324b827124d89d7f3f4c88fa72f9b4c60383b2823df5dc8c":"belt_west",
        "1b6e5c47d08acddd4ecea780fdeed5f8d857a8f4c5302c21aa40101e6c18edf2":"belt_south"}),
    "hint":((0,149,110,160),{
        "24ec84d8e49bda6d17ce5ec12a23bcf996d7af1a2b8a8fe54b025089f7a8754b":"outpost_online",
        "6fb55cb3eff948966575f673d395bbcbac534fbee698095c4ab7ba2a8240b95e":"build_hint",
        "841f805935be1fe94882752b313e4e60391900e73076a596716a361df19eeba1":"extractor"}),
    "collect":((140,149,240,160),{"2bf018666c35abedb977f21d55cebe96690cb22ae842d7c45bb901bd035c04df":"collect"}),
    "online":((160,138,236,148),{"e922495d08503d7da626f1ee029ccd870881f9340e8e1d81b434d1ce6214d5e0":"online"}),
    "category":((97,25,141,36),{"ad9e7da60ecdf84c02e5678cd455a8a3b2573376bb76cb5bb751f4e5db5f663a":"belts"}),
    "north":((5,52,118,66),{"f183a951d15a110740bea8b3d4b7e3c1cea7fe032d5f33a1b9e2ab1abdb29d0d":"north"}),
    "west":((121,66,235,80),{"538e2b5e622bbefe1a2d2a8ee1348680cd65ec2b3f868544df15b470f3fbf46c":"west"}),
    "south":((5,66,118,80),{"21b1448d7965290db3261e2067db2c59d1cb6e96ed73d4fb8babbe714b0a7f88":"south"}),
}
COMMANDS=("RIGHT","SELECT","LEFT","LEFT","PLACE","EXIT","WAIT_OUTPUT","FACE","COLLECT","OPEN","BELTS","WEST","SELECT_WEST","UP","UP","LEFT","PLACE_WEST","REOPEN","SOUTH","SELECT_SOUTH","LEFT","PLACE_SOUTH","EXIT","WAIT_TRANSFER")
# Guards after Storage placement. Unknown features never satisfy a guard.
RULES=(
    {"context":"world","inventory":"0/1","hint":"outpost_online"},
    {"context":"world","inventory":"0/1","hint":"build_hint"},
    {"context":"world","inventory":"0/1","label":"output_full","hint":"extractor","collect":"collect","online":"online"},
    {"context":"world","inventory":"4/1","label":"output_empty","hint":"extractor","collect":"collect","online":"online"},
    {"context":"catalogue","factory_storage":True},
    {"context":"catalogue","category":"belts","highlight":"north","ready":True},
    {"context":"catalogue","category":"belts","highlight":"west","ready":True},
    {"context":"belt_tool","label":"belt_west","site":"invalid","inventory":"4/1"},
    {"context":"belt_tool","label":"belt_west","site":"invalid","inventory":"4/1"},
    {"context":"belt_tool","label":"belt_west","site":"place_prompt","inventory":"4/1"},
    {"context":"belt_tool","label":"belt_west","site":"place_prompt","inventory":"4/1"},
    {"context":"belt_tool","label":"belt_west","site":"invalid","inventory":"3/1"},
    {"context":"catalogue","category":"belts","highlight":"west","ready":True},
    {"context":"catalogue","category":"belts","highlight":"south","ready":True},
    {"context":"belt_tool","label":"belt_south","site":"invalid","inventory":"3/1"},
    {"context":"belt_tool","label":"belt_south","site":"place_prompt","inventory":"3/1"},
    {"context":"belt_tool","label":"belt_south","site":"invalid","inventory":"2/1"},
    {"context":"world","inventory":"2/1","label":"output_empty","hint":"extractor","collect":"collect","online":"online"},
    {"context":"world","inventory":"2/1","label":"output_one","hint":"extractor","collect":"collect","online":"online"},
)


def belt_cursor(im,site):
    if site not in storage.COLORS:return None
    p=im.load();color=storage.COLORS[site];found=[]
    for y in range(12,122):
        for x in range(225):
            if p[x,y]==p[x+15,y]==p[x,y+15]==p[x+15,y+15]==color and all(p[x+i,y]==p[x+i,y+15]==p[x,y+i]==p[x+15,y+i]==color for i in range(16)):found.append([x,y])
    return found[0] if len(found)==1 else None


def perceive(png):
    base=storage.perceive(png);m=base["menu"]
    with Image.open(io.BytesIO(png)) as source:im=source.convert("RGB")
    def h(box):return hashlib.sha256(im.crop(box).tobytes()).hexdigest()
    def match(name):box,digest=REGIONS[name];return h(box)==digest
    v={k:values.get(h(box)) for k,(box,values) in REGION_SIGNATURES.items()}
    v.update(storage=base,context="unknown",highlight=None,ready=False,factory_storage=False,site=None,cursor=None)
    if m["context"]=="catalogue":
        v.update(context="catalogue",factory_storage=m["category"]=="factory" and m["highlight"]=="storage" and m["readiness"]=="need_materials",ready=match("ready"))
        choices=[v[x] for x in ("north","south","west") if v[x] is not None]
        if v["category"]=="belts" and len(choices)==1:v["highlight"]=choices[0]
    elif hud(png)["screen_context"]=="hud_visible":
        if v["label"] in ("belt_west","belt_south"):
            site="invalid" if match("invalid") else "place_prompt" if match("place") else None
            v.update(context="belt_tool",site=site,cursor=belt_cursor(im,site))
        elif m["context"]!="placement_tool":v["context"]="world"
    return v


def decide(v,history,previous):
    n=len(history)
    if type(history) is not tuple or history!=COMMANDS[:n] or n>len(COMMANDS):raise ValueError("invalid objective history")
    if n<=5:
        cmd=storage.decide(v["storage"],history,previous["storage"]["cursor"] if previous else None)
        return "EXIT" if n==5 and cmd=="STOP" else cmd
    rule=RULES[n-6]
    if any(v.get(k)!=expected for k,expected in rule.items()):return "ABORT"
    if v["context"]=="belt_tool":
        c=v["cursor"]
        if c is None:return "ABORT"
        if n in (14,15,16,17,21,22):
            if previous is None or previous["cursor"] is None:return "ABORT"
            dx=c[0]-previous["cursor"][0];dy=c[1]-previous["cursor"][1]
            if n in (14,15) and not (dx==0 and -16<=dy<0):return "ABORT"
            if n in (16,21) and not (dy==0 and -16<=dx<0):return "ABORT"
            if n in (17,22) and (dx or dy):return "ABORT"
    return COMMANDS[n] if n<len(COMMANDS) else "STOP"
