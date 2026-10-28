"""aqi2 最小回合：Observation → Body/Room → 候选 → 一条命令。"""
import json
from aqi2.session import Session
from aqi2.mind import choose
from aqi2.result import judge
from aqi2.feedback import learn

def one_turn(session):
    try:
        body = session.body()
        room = session.room()
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}
    inv_obs = session.run("i")
    inv = inv_obs.get("inventory") or []
    containers = {}
    if any("hulu" in str(x).lower() for x in inv):
        from aqi2.containers import Container
        item = session.run("look Hulu")
        c = Container.from_item("hulu", item.parsed)
        if c: containers["hulu"] = c
    drv, cands = choose(body, room, inv, containers)
    if not cands:
        return {"body": body.to_dict(), "room": room.to_dict(), "drives": drv.__dict__,
                "chosen": None, "candidates": []}
    c = cands[0]
    raw = session.cli.send(c.cmd, timeout=12)
    after = session.body()
    bd, ad = body.to_dict(), after.to_dict()
    # 超过 10 秒的饥渴缓存只作背景，不参与本次动作因果
    for d in (bd, ad):
        if d.get("ages", {}).get("water", 0) > 10: d.pop("water", None)
        if d.get("ages", {}).get("food", 0) > 10: d.pop("food", None)
    res = judge(c.cmd, bd, ad, raw)
    facts = learn(c.cmd, raw, body.to_dict(), after.to_dict())
    return {"body": body.to_dict(), "room": room.to_dict(), "drives": drv.__dict__,
            "chosen": c.cmd, "score": c.score, "raw": raw,
            "result": res.to_dict(), "facts": facts,
            "candidates": [{"cmd": x.cmd, "score": x.score} for x in cands[:5]]}
