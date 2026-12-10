"""PT2A.1: deterministic offline summaries of validated frame observations.

These are sampled transitions and action-window measurements, not causal
claims, hit confirmation, player-visible information or policy inputs.
"""
import json
from pathlib import Path

TRANSITIONS=("mode","menu_confirm","dir","attack_kind","locomotion","raid_active",
             "hp","scrap","stone","metal","components")
INVENTORY=("scrap","stone","metal","components")
INFRA=("active_count","power_gen","power_used","power_demand","battery_count","battery_capacity",
       "battery_charge","battery_draw","energy_stored","store","solar_watts","tech_level",
       "research_at","research_ticks","raid_target","raid_number")
INFRA_TRANSITIONS=("active_count","power_gen","power_used","power_demand","battery_count",
                   "battery_capacity","store","tech_level","research_at","raid_target","raid_number")

def derive(report,manifest):
    if report.get("status")!="TELEMETRY_VALID" or report.get("errors") or report.get("sampling")!="every_frame":
        raise ValueError("validated per-frame observations required")
    rows=report["observations"]
    total=sum(s["frames"] for s in manifest["steps"])
    if len(rows)!=total+1 or any(r["relative_frame"]!=i for i,r in enumerate(rows)):
        raise ValueError("incomplete per-frame observation sequence")
    profile=manifest.get("telemetry_profile","core")
    if profile not in ("core","infrastructure") or report.get("profile","core")!=profile:
        raise ValueError("observation profile mismatch")
    transitions=TRANSITIONS+INFRA_TRANSITIONS if profile=="infrastructure" else TRANSITIONS
    events=[]
    actions=[]
    start=0
    for step in manifest["steps"]:
        end=start+step["frames"]
        window=rows[start:end+1]
        before,after=window[0],window[-1]
        path=0
        moving=0
        tick_changes=0
        for prev,cur in zip(window,window[1:]):
            distance=abs(cur["px"]-prev["px"])+abs(cur["py"]-prev["py"])
            path+=distance
            moving+=bool(distance)
            tick_changes+=cur["tick"]!=prev["tick"]
            for field in transitions:
                if prev[field]!=cur[field]:
                    events.append({"relative_frame":cur["relative_frame"],
                                   "emulator_frame":cur["emulator_frame"],
                                   "action":step["label"],"field":field,
                                   "previous":prev[field],"observed":cur[field]})
        actions.append({"action":step["label"],"mask":step["mask"],
                        "first_relative_frame":start+1,"last_relative_frame":end,
                        "frames":step["frames"],"position_start":[before["px"],before["py"]],
                        "position_end":[after["px"],after["py"]],
                        "delta_x":after["px"]-before["px"],"delta_y":after["py"]-before["py"],
                        "sampled_manhattan_path_px":path,"frames_with_position_change":moving,
                        "frames_with_tick_change":tick_changes,
                        "tick_start":before["tick"],"tick_end":after["tick"],
                        "stamina_start":before["stamina"],"stamina_end":after["stamina"],
                        "stamina_min_including_start":min(r["stamina"] for r in window),
                        "hp_start":before["hp"],"hp_end":after["hp"],
                        "attack_kinds_observed":sorted({r["attack_kind"] for r in window[1:]}),
                        "locomotion_states_observed":sorted({r["locomotion"] for r in window[1:]}),
                        "inventory_delta":{k:after[k]-before[k] for k in INVENTORY}})
        if profile=="infrastructure":
            actions[-1]["infrastructure"]={k:{"start":before[k],"end":after[k],
                    "min":min(r[k] for r in window),"max":max(r[k] for r in window)} for k in INFRA}
        start=end
    return {"schema":1,"status":"DIAGNOSTIC_EVENTS_DERIVED","release":manifest["release"],
            "rom_sha256":manifest["rom_sha256"],"telemetry_schema_sha256":manifest["telemetry_schema_sha256"],
            "sampling":"every_frame","frames":total,"observations":len(rows),
            **({"profile":"infrastructure"} if profile=="infrastructure" else {}),
            "events":events,"actions":actions,
            "scope":"sampled state changes and action windows; no causality or hit confirmation",
            "gameplay_acceptance":"NOT_ASSESSED","state_determinism":"NOT_ASSESSED",
            "player_visible_fairness":"NOT_ASSESSED"}
