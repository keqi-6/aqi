from aqi.memory import actions
def _history(cmd):
    """从动作库里查这个命令的成功率。"""
    base = cmd.split()[0].lower()
    ok = fail = 0
    for h in actions.known():
        meta = h.get("meta") or {}
        if meta.get("cmd") == base:
            ok += int(meta.get("ok", 0)); fail += int(meta.get("fail", 0))
    return (ok, fail)

def stage_select(ctx, state, world):
    aims = [a["id"] for a in (world.get("aims") or [])]
    hp = state.get("hp_num") or {}
    plans = world.get("plans_draft") or []
    scored = []
    for p in plans:
        ok, fail = _history(p["cmd"])
        if fail > ok and fail >= 2:
            continue
        s = 0.5 + 0.5 * (ok / (ok + fail + 1))
        # 需求匹配：饿了优先吃的，渴了优先喝的
        c = p["cmd"].lower()
        if "eat" in c and (hp.get("food", 999) < 100 or "food" in aims): s += 0.25
        if "drink" in c and (hp.get("water", 999) < 60 or "water" in aims): s += 0.25
        if "buy" in c and world.get("broke"): s -= 0.4
        if p.get("kind") == "learn": s += 0.1   # 探索一点加成
        drv = world.get("drives") or {}
        if p.get("kind") == "move" and (drv.get("好奇") or 0) > 0.55: s += 0.15
        if c.startswith("sleep") and (drv.get("困") or 0) > 0.85: s += 0.25
        if c.startswith("get") and (hp.get("food") or 999) < 80: s += 0.15
        if c.startswith("fill") and (hp.get("water") or 999) < 200: s += 0.12
        if c == "jq" and not (world.get("objectives_pending")):
            s += 0.25 if (drv.get("想挣钱") or 0) > 0.5 else 0.1
        if c.startswith("sell") and world.get("broke"): s += 0.2
        scored.append((round(s, 2), p))
    scored.sort(key=lambda x: -x[0])
    VERBS = {"north","south","east","west","northeast","northwest","southeast","southwest",
             "up","down","climb","fill","drink","eat","get","ask","look","jq","buy","sell","sleep","i","hp","sc","list"}
    seen, out = set(), []
    for s, p in scored:
        c = str(p.get("cmd") or "").strip()
        if not c or c in seen or len(c) > 40: continue
        if "：" in c or "只在" in c or c.split()[0].lower() not in VERBS: continue
        seen.add(c)
        out.append({"cmd": c, "why": p.get("why", ""), "score": s})
        if len(out) >= 6: break
    world["candidates"] = out
    return len(out)
