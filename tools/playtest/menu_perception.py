"""PT2C.2: narrow screen-only Factory/Storage selection perception."""
import hashlib
import io
from PIL import Image
from player_perception import perceive

# Signatures of bounded visible UI regions, not full-screen or scenario hashes.
REGIONS={
    "catalogue":((0,0,240,22),"e1c06ae3e4d6f1e8c7240c6b55d808470ccba41e3de03e7cb80f56eb23b159f4"),
    "factory":((143,25,187,36),"0cb893ce0ed24f63128b0bee3eb9b0d4a0c03b7eabcefb15571db0b436bbe58e"),
    "extractor_highlight":((5,52,118,66),"59af5c797e978dcdb2c0a6a323c736e698f32b1775cbc46a8e8796642b4f1c93"),
    "storage_highlight":((121,52,235,66),"392d9fc9cdacef821ac7289a0923ce3dfc2f749eb4d1f06d18de6e8403d75966"),
    "ready":((160,113,235,126),"a43d086d4840fedf6bef9af84b8b99a2825269d026c83bfde96904cf37994809"),
    "not_ready":((160,113,235,126),"5db8d1d6479f34b37ac35bc2b9436560486487c1c78e9396ca27806825ce591a"),
    "storage_tool":((4,138,110,148),"4cb267d9d350ed6fff63336af24e619fb02515927fea3545852b46986b503922"),
    "extractor_tool":((4,138,110,148),"2d550526ff48dee63c54bacf542f1d735b4044493f54138d1239b5b60b8b4019"),
    "invalid":((160,138,236,148),"06a586bfd51885a3e415951452d7fa2cc78851e1cd7ce5e9577479cb21fbde3a"),
    "place":((160,138,236,148),"0571b74532052796e9a170ec67ca9625c8ebb755d84970993333a049f0f9f7ae"),
}


def menu_view(png):
    base=perceive(png)  # validates PNG before the additional bounded crops
    with Image.open(io.BytesIO(png)) as source:
        im=source.convert("RGB")
    def matches(name):
        box,expected=REGIONS[name]
        return hashlib.sha256(im.crop(box).tobytes()).hexdigest()==expected
    result=dict(version=1,context="unknown",category=None,highlight=None,readiness=None,tool=None,site=None)
    if matches("catalogue"):
        result["context"]="catalogue"
        if matches("factory"):
            result["category"]="factory"
            selected=[x for x in ("extractor","storage") if matches(x+"_highlight")]
            if len(selected)==1:
                result["highlight"]=selected[0]
                result["readiness"]="ready" if matches("ready") else "need_materials" if matches("not_ready") else None
    elif base["screen_context"]=="hud_visible":
        site="invalid" if matches("invalid") else "place_prompt" if matches("place") else None
        tools=[x for x in ("extractor","storage") if matches(x+"_tool")]
        if site is not None and len(tools)==1:
            result.update(context="placement_tool",tool=tools[0],site=site)
    return result
