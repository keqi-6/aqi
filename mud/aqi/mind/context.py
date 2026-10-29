"""当下判断的上下文调度：不是把所有模块都塞进去，而是按显著性+预算选块。
参考 LIDA 的 codelet 竞争 / CoALA 的工作记忆。
"""
ALWAYS = {"身体": 1.0}

def _b_affect(state, world):
    try:
        from aqi.social import affect
        k, v = affect.dominant()
        return (affect.tone(), 0.9) if v >= 0.45 else ("", 0.0)
    except Exception:
        return "", 0.0

def _b_self(state, world):
    st = world.get("last_state") or state or {}
    drv = world.get("drives") or {}
    score = 0.0
    if world.get("loop_warn"): score = max(score, 0.7)
    if (drv.get("困") or 0) > 0.85: score = max(score, 0.5)
    if not world.get("candidates"): score = max(score, 0.4)
    if score < 0.35: return "", 0.0
    try:
        from aqi.memory import selfmodel
        t = (selfmodel.load() or "").strip()
        return (t[-180:], score) if t else ("", 0.0)
    except Exception:
        return "", 0.0

def _b_people(state, world):
    drv = world.get("drives") or {}
    npcs = state.get("npcs") or []
    score = 0.0
    if npcs: score = 0.6
    if (drv.get("关系") or 0) < 0.4 or (drv.get("想说话") or 0) > 0.6: score = max(score, 0.5)
    if score < 0.35: return [], 0.0
    try:
        from aqi.social import people
        return people.top(2), score
    except Exception:
        return [], 0.0

def _b_skills(state, world):
    drv = world.get("drives") or {}
    score = 0.0
    if world.get("route") or world.get("aims"): score = 0.5
    if (drv.get("好奇") or 0) > 0.6 and not world.get("route"): score = max(score, 0.5)
    if score < 0.35: return [], 0.0
    try:
        from aqi.memory import skills
        rows = [r for r in skills._all() if r["ok"] > r["fail"] and "→" not in r["cmd"]]
        rows.sort(key=lambda r: r["ok"], reverse=True)
        return [r["cmd"] for r in rows[:3]], score
    except Exception:
        return [], 0.0

def _b_notes(state, world):
    loc = str(state.get("location") or "")
    score = 0.5 if any(k in loc for k in ("镇", "铺", "店", "集", "街")) else 0.0
    if world.get("shop"): score = max(score, 0.5)
    if score < 0.35: return [], 0.0
    try:
        import sqlite3
        from aqi.core import store as S
        c = sqlite3.connect(S.DB)
        rows = c.execute("SELECT text FROM docs WHERE ns='notes' AND status='active' ORDER BY updated DESC LIMIT 2").fetchall()
        c.close()
        return [r[0] for r in rows if r[0]], score
    except Exception:
        return [], 0.0

def _b_index(state, world):
    v = world.get("memory_index") or ""
    if not v: return "", 0.0
    drv = world.get("drives") or {}
    score = 0.6 if (world.get("aims") or (drv.get("好奇") or 0) > 0.6) else 0.4
    return v, score

def _b_recipes(state, world):
    idx = world.get("recipe_index") or ""
    steps = world.get("recipe_steps") or []
    if not idx: return "", 0.0
    score = 0.8 if steps else 0.5
    return {"索引": idx, "步骤": steps}, score

def _b_notices(state, world):
    n = (world.get("notices") or [])[-2:]
    return (n, 0.9) if n else ([], 0.0)

def _b_stock(state, world):
    s = world.get("stock") or {}
    if not s or s.get("water") is None: return "", 0.0
    try:
        from aqi.mind import habits as _h
        need = _h.needs_restock(s)
    except Exception:
        need = False
    txt = f"水 {s['water']:.0%}、食物 {s['food']:.0%}；果子 {s.get('food_items',0)} 个、容器 {s.get('containers',0)} 个"
    try:
        from aqi.body import containers
        _d = containers.describe()
        if _d:
            txt += "；水壶 " + _d
    except Exception:
        pass
    return txt, (0.65 if need else 0.2)

def _b_ready(state, world):
    r = world.get("readiness") or {}
    if not r: return "", 0.0
    try:
        from aqi.mind import readiness as _rd
        txt = _rd.summary(state)
    except Exception:
        txt = ""
    return (txt, 0.7) if not r.get("ready") else ("水粮已满", 0.15)

def _b_card(state, world):
    try:
        from aqi.mind import card as _c
        t = _c.summary(3)
    except Exception:
        t = ""
    if not t: return "", 0.0
    drv = world.get("drives") or {}
    score = 0.55 if (world.get("aims") or (drv.get("好奇") or 0) > 0.5) else 0.3
    return t, score

def _b_map(state, world):
    try:
        from aqi.mind import mapview
        t = mapview.text(state, 7)
    except Exception:
        t = ""
    if not t: return "", 0.0
    drv = world.get("drives") or {}
    score = 0.55 if (world.get("aims") or (drv.get("好奇") or 0) > 0.5 or not (world.get("quest") or {}).get("has_task")) else 0.3
    return t, score

def _b_nav(state, world):
    t = world.get("nav_text") or ""
    return (t, 0.9) if t else ("", 0.0)

def _b_lesson(state, world):
    try:
        from aqi.memory import lessons as _ls
        t = _ls.recent(2)
    except Exception:
        t = []
    return (t, 0.5) if t else ([], 0.0)

def _b_reg(state, world):
    try:
        from aqi.mind import card as _c
        return _c.register() + "。比如：" + _c.examples(), 0.35
    except Exception:
        return "", 0.0

def _b_broadcast(state, world):
    try:
        from aqi.mind import workspace as _w
        b = _w.broadcast()
        if b:
            return ([{"channel": x.get("channel"), "text": x.get("text"), "why": x.get("why")} for x in b[:4]], 0.95)
    except Exception:
        pass
    return [], 0.0

def _b_exp(state, world):
    try:
        from aqi.mind import experience
        return experience.brief(state, world), 0.5
    except Exception:
        return "", 0.0

def _b_memory(state, world):
    # 同一轮已经由 recall_llm 按处境选过记忆：直接复用，避免第二套程序排序
    _picked = (world or {}).get("recall_llm_items") or []
    if _picked:
        return "；".join(str(x)[:60] for x in _picked[:3]), 0.6
    try:
        from aqi.memory import facade as _mf
        aims = world.get("aims") or []
        q = " ".join([str(state.get("location") or ""),
                      str((aims[0] or {}).get("aim") if aims else ""),
                      str(world.get("jq_hint") or "")])
        pack = _mf.context_pack(q, world="mud", k=3, budget_chars=220)
        items = pack.get("items") or []
        if not items:
            return "", 0.0
        return "；".join(f"{it['text'][:60]}（{it.get('why', '')}）"
                         for it in items), 0.6
    except Exception:
        return "", 0.0


BLOCKS = {
    "情绪": (40, _b_affect),
    "对自己的了解": (180, _b_self),
    "在意的人": (60, _b_people),
    "学会的做法": (60, _b_skills),
    "记下的零碎": (60, _b_notes),
    "记忆索引": (140, _b_index),
    "相关记忆": (120, _b_memory),
    "会做的配方": (90, _b_recipes),
    "通知": (60, _b_notices),
    "储备": (50, _b_stock),
    "整备": (50, _b_ready),
    "你现在的样子": (120, _b_card),
    "走过的路": (150, _b_map),
    "语域": (80, _b_reg),
    "此刻广播": (80, _b_broadcast),
    "经验": (110, _b_exp),
    "找地方": (90, _b_nav),
    "教训": (70, _b_lesson),
}

def select(state, world, budget=320):
    """返回 (ctx, chosen)。按分数降序填预算。"""
    scored = []
    for name, (cost, fn) in BLOCKS.items():
        try:
            val, score = fn(state, world)
        except Exception:
            continue
        if score > 0 and (val or val == 0):
            scored.append((score, name, val, cost))
    scored.sort(key=lambda x: -x[0])
    ctx, chosen, used = {}, [], 0
    for score, name, val, cost in scored:
        if used + cost > budget: continue
        ctx[name] = val; used += cost; chosen.append(name)
    return ctx, chosen

def build(state, world):
    """兼容旧接口。"""
    return select(state, world)[0]
