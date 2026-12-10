"""Offline recommendation pilot: select Storage, never place a structure."""
FIELDS={"version","context","category","highlight","readiness","tool","site"}
HISTORIES=((),("RIGHT",),("A",),("RIGHT","A"))


def recommend(view,issued=()):
    """Consume only current menu features and prior issued selection commands.

    A caller must supply fresh screen observations and actual issued history.
    A recommendation is not execution or proof of input consumption.
    """
    if type(view) is not dict or set(view)!=FIELDS or view["version"]!=1:
        raise ValueError("expected menu perception v1 only")
    if type(issued) is not tuple or issued not in HISTORIES:
        raise ValueError("invalid bounded selection history")
    if view["context"]=="placement_tool" and view["tool"]=="storage" and view["site"] in ("invalid","place_prompt"):
        return {"status":"SELECTED","keys":[],"reason":"storage_tool_visible"}
    if view["context"]=="catalogue" and view["category"]=="factory":
        if view["highlight"]=="extractor" and not issued:
            return {"status":"RECOMMEND","keys":["RIGHT"],"hold_frames":18,"release_frames":30,"reason":"storage_adjacent"}
        if view["highlight"]=="storage" and view["readiness"]=="ready" and "A" not in issued:
            return {"status":"RECOMMEND","keys":["A"],"hold_frames":18,"release_frames":30,"reason":"storage_highlight_ready"}
    return {"status":"WAIT","keys":[],"reason":"await_visible_confirmation_or_unsupported"}
