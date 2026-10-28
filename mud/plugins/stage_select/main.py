"""阶段：选择。用统一效用仲裁（Utility AI），不再各加各的分。"""
import sys
sys.path.insert(0, "/opt/qqbot/mud")

def _history(cmd):
    try:
        from aqi.memory import skills
        r = next((x for x in skills._all() if x["cmd"] == cmd), None)
        return (r["ok"], r["fail"]) if r else (0, 0)
    except Exception:
        return (0, 0)

def stage_select(ctx, state, world):
    plans = world.get("plans_draft") or []
    try:
        from aqi.mind import utility as U
        from aqi.mind import survival as _sv
    except Exception:
        world["candidates"] = []
        return 0
    cands = []
    for p in plans:
        cmd = str(p.get("cmd") or "").strip()
        if not cmd or len(cmd) > 40: continue
        if "：" in cmd or "只在" in cmd: continue
        if cmd.split()[0].lower() not in U.VERBS: continue
        ok, fail = _history(cmd)
        _info = cmd.split()[0].lower() in ("jq", "look", "hp", "i", "score", "skills", "localmaps", "lm", "help")
        if fail > ok and fail >= 2 and not _info and not _sv.is_survival(cmd): continue
        cands.append({"cmd": cmd, "why": p.get("why", ""), "kind": p.get("kind", ""), "need": p.get("need", ""),
                      "plan_steps": p.get("plan_steps") or [], "goal": p.get("goal", "")})
    seen, uniq = set(), []
    for c in cands:
        _k = c["cmd"].lower()
        if _k in seen: continue
        seen.add(_k); uniq.append(c)
    ranked = U.rank(uniq, state, world, k=6)
    # Sims 式：前几名里按分差软随机，避免每轮都做"最优解"
    if len(ranked) >= 2:
        import random
        top = ranked[:3]
        wts = [max(0.05, s) ** 2 for s, _, _ in top]
        pick = random.choices(range(len(top)), weights=wts, k=1)[0]
        if pick:
            ranked[0], ranked[pick] = ranked[pick], ranked[0]
    world["candidates"] = [{"cmd": c["cmd"], "why": c.get("why", ""), "score": s,
                            "plan_steps": c.get("plan_steps") or [], "goal": c.get("goal", ""),
                            "why_score": U.explain(cons)} for s, c, cons in ranked]
    return len(world["candidates"])
