"""ContextPack：决策前的只读上下文。

不调用旧 refresh/context 的写副作用；只读 runtime/store/world，拼一段
给 mind.decide(memory=...) 的文本。缺模块就跳过，绝不编。
"""
import time


def _active_intention():
    try:
        from aqi.core import runtime
        from aqi.mind import intentions as _I
        items = _I.all() or []
        act = [i for i in items if i.get("status") == "active"]
        act.sort(key=lambda x: (-float(x.get("progress", 0)), -float(x.get("last", 0))))
        return act[0] if act else None
    except Exception:
        return None


def _task(world):
    try:
        from aqi.mind import quest
        q = quest.parse((world or {}).get("jq_hint") or "")
        if q.get("raw"):
            return q
    except Exception:
        pass
    return {}


def _route(state):
    try:
        from aqi.mind import route
        loc = (state or {}).get("location") or ""
        if not loc:
            return ""
        room, dirs = route.toward_room(loc)
        if dirs:
            return f"往{room}：{' → '.join(dirs[:4])}"
    except Exception:
        pass
    return ""


def _gaps():
    try:
        from aqi.mind import info
        gs = info.gaps() or {}
        out = []
        for k, v in list(gs.items())[:5]:
            if (v or {}).get("closed"):
                continue
            goal = (v or {}).get("goal") or k
            asked = "、".join((v or {}).get("asked") or [])
            out.append(f"{goal}" + (f"（问过：{asked}）" if asked else ""))
        return "；".join(out)
    except Exception:
        return ""


def _npc_topics(world):
    d = (world or {}).get("npc_topics") or {}
    out = []
    for npc, v in list(d.items())[:5]:
        ts = (v or {}).get("topics") or []
        if ts:
            out.append(f"{npc}：{'、'.join(str(x) for x in ts[:10])}")
    return "；".join(out)


def _attempts(world):
    att = (world or {}).get("npc_ask_attempts") or {}
    out = []
    for npc, topics in list(att.items())[:6]:
        for topic, v in list((topics or {}).items())[:6]:
            status = (v or {}).get("status") or "?"
            listed = (v or {}).get("listed")
            tag = "" if listed is None else ("列表内" if listed else "列表外")
            out.append(f"{npc}.{topic}:{status}{('/' + tag) if tag else ''}")
    return "；".join(out)


def _help(world):
    hc = (world or {}).get("help_cache") or {}
    if not hc:
        return ""
    out = []
    top = hc.get("top") or {}
    ts = top.get("topics") or []
    if ts:
        out.append("help 主题：" + "、".join(str(x) for x in ts[:8]))
    for k, v in list(hc.items())[-2:]:
        if k == "top":
            continue
        txt = str((v or {}).get("text") or "").replace("\n", " ")[:100]
        if txt:
            out.append(f"{k}: {txt}")
    return "；".join(out)


def _cmd_log(world):
    log = (world or {}).get("command_log") or {}
    rows = sorted(log.items(), key=lambda kv: float((kv[1] or {}).get("at") or 0))[-8:]
    return "、".join(f"{c}×{int((e or {}).get('n', 0))}" for c, e in rows)


def build(state, world):
    state = state or {}
    world = world or {}
    parts = []
    q = _task(world)
    if q:
        parts.append("任务：" + str(q.get("raw") or "")[:160])
        if q.get("action"):
            parts.append("可执行：" + str(q["action"]))
    it = _active_intention()
    if it:
        parts.append(f"惦记：{it.get('goal', '')}（{it.get('next', '')}）")
    route = _route(state)
    if route:
        parts.append("路线：" + route)
    gaps = _gaps()
    if gaps:
        parts.append("不知道：" + gaps)
    topics = _npc_topics(world)
    if topics:
        parts.append("NPC 能答：" + topics + "（列表外通常只会得到不知道；可自己试）")
    if topics or (world.get("npc_ask_attempts")):
        parts.append("世界限制：ask 要同房间；连续发话会被打断；列表外通常无信息。")
    attempts = _attempts(world)
    if attempts:
        parts.append("问过：" + attempts)
    help_text = _help(world)
    if help_text:
        parts.append("说明：" + help_text)
    log = _cmd_log(world)
    if log:
        parts.append("试过：" + log)
    if world.get("stagnation_notice"):
        parts.append("注意：" + str(world["stagnation_notice"]))
    return "\n".join(parts)[:2400]
