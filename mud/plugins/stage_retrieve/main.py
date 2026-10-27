import actions

def stage_retrieve(ctx, state, world):
    cands = []
    loc = state.get("location") or ""
    for d in (state.get("exits") or []):
        cands.append({"kind": "move", "cmd": d, "why": "出口", "need": "explore"})
    CONTAINERS = ("hulu", "jiudai", "dai", "hu", "wan", "ping")
    for it in (state.get("inventory") or [])[:8]:
        low = str(it).lower()
        if any(c in low for c in CONTAINERS):
            cands.append({"kind": "use", "cmd": f"drink {it}", "why": "容器", "need": "water"})
        else:
            cands.append({"kind": "use", "cmd": f"eat {it}", "why": "背包里有", "need": "food"})
    for s in (world.get("shop") or [])[:6]:
        cands.append({"kind": "buy", "cmd": f"buy {s['id']}", "why": f"货架：{s.get('price','')}", "need": "food"})
    for m in (world.get("means") or [])[:3]:
        cands.append({"kind": "mean", "cmd": "", "why": m.get("how", ""), "where": m.get("where", ""), "need": "goal"})
    t = world.get("try_cmd")
    if t: cands.append({"kind": "learn", "cmd": f"help {t}", "why": "没试过的命令", "need": "curiosity"})
    world["candidates_raw"] = cands
    return len(cands)
