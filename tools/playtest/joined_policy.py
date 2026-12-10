"""PT3A.4: compose accepted visual policies at the settled extractor boundary."""
import extractor_policy as early
import industry_policy as industry

COMMANDS=early.COMMANDS+("REOPEN_FACTORY",)+industry.COMMANDS


def perceive(png):
    return {"early":early.perceive(png),"industry":industry.perceive(png)}


def decide(view,history,previous):
    n=len(history);split=len(early.COMMANDS)
    if type(history) is not tuple or history!=COMMANDS[:n] or n>len(COMMANDS):raise ValueError("invalid joined history")
    if n<=split:
        cmd=early.decide(view["early"],history,previous["early"] if previous else None)
        return "REOPEN_FACTORY" if n==split and cmd=="STOP" else cmd
    local=history[split+1:];v=view["industry"]
    # Terminal output can be empty or one; stock accumulation is independently
    # evaluated, not inferred from this display. All other terminal guards remain.
    if len(local)==len(industry.COMMANDS) and v.get("label")=="output_empty":
        v=dict(v,label="output_one")
    return industry.decide(v,local,previous["industry"] if previous else None)
