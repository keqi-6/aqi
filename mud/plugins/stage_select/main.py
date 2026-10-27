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
    try:
        from aqi.mind import survival as _surv
        _urg = _surv.urgency(state)
    except Exception:
        _urg = {"level": 0}
    for p in plans:
        ok, fail = _history(p["cmd"])
        try:
            from aqi.mind import survival as _sv0
            _is_surv = _sv0.is_survival(p["cmd"])
        except Exception:
            _is_surv = False
        if fail > ok and fail >= 2 and not _is_surv:
            continue
        s = 0.5 + 0.5 * (ok / (ok + fail + 1))
        # 需求匹配：饿了优先吃的，渴了优先喝的
        c = p["cmd"].lower()
        # 舒适带：不难受时不主动吃喝，把机会让给别的事
        if "eat" in c and (hp.get("food", 999) < 100 or "food" in aims): s += 0.25
        if "eat" in c and (hp.get("food") or 999) > 180 and _urg.get("level", 0) == 0: s -= 0.35
        if "drink" in c and (hp.get("water", 999) < 60 or "water" in aims): s += 0.25
        if ("drink" in c or "fill" in c) and (hp.get("water") or 999) > 70 and _urg.get("level", 0) == 0: s -= 0.35
        if "buy" in c and world.get("broke"): s -= 0.4
        if p.get("kind") == "learn": s += 0.1   # 探索一点加成
        drv = world.get("drives") or {}
        if p.get("kind") == "move" and (drv.get("好奇") or 0) > 0.55: s += 0.15
        if c.startswith("sleep") and (drv.get("困") or 0) > 0.85: s += 0.25
        if c.startswith("sleep"):
            try:
                from aqi.memory import skills as _sk
                _row = next((r for r in _sk._all() if r["cmd"] == "sleep"), None)
                if _row and _row["fail"] > _row["ok"]: s -= 0.4
            except Exception:
                pass
        # 前沿：往没走过的出口加偏置
        try:
            from aqi.mind import frontier as _fr
            import json as _json
            import os as _os
            _m = _json.load(open(_os.path.join(_os.environ.get("AQI_MUD", "/opt/qqbot/mud"), "map.json")))
            _un = _fr.frontier(state, _m)
            if p.get("kind") == "move" and p["cmd"] in _un: s += 0.3
        except Exception:
            pass
        # 重复惩罚
        _recent = (world.get("recent_cmds") or [])[-6:]
        s -= 0.12 * min(3, _recent.count(p["cmd"]))
        # 节奏
        _ag = (world.get("agenda") or {}).get("phase")
        if _ag == "白天" and (p.get("kind") == "move" or p["cmd"].startswith(("ask", "jq", "list", "buy"))): s += 0.1
        if _ag == "夜里" and p["cmd"].startswith("sleep"): s += 0.2
        if c.startswith("get") and (hp.get("food") or 999) < 80: s += 0.15
        if c.startswith("fill") and (hp.get("water") or 999) < 200: s += 0.12
        if c == "jq" and not (world.get("objectives_pending")):
            s += 0.25 if (drv.get("想挣钱") or 0) > 0.5 else 0.1
        if c.startswith("sell") and world.get("broke"): s += 0.2
        try:
            s += _surv.multiplier(_urg.get("level", 0), p["cmd"])
            from aqi.mind import readiness as _rd
            _r = world.get("readiness") or {}
            _loc = state.get("location") or ""
            _at_supply = bool(world.get("supply_here")) and world.get("supply_here") == _loc
            if _r and not _r.get("ready"):
                if p.get("kind") == "move": s -= 0.2 if _at_supply else 0.05
                if p.get("need") in ("ready", "water", "food", "stock"): s += 0.2 if _at_supply else 0.05
        except Exception:
            pass
        except Exception:
            pass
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
