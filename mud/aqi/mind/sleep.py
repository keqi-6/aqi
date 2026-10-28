"""睡觉：困了要自己找地方睡。
- 认识床（房间名/描述/亲自睡成功）
- 困到阈值且没床 → 生成"找个地方睡"的意图（需求驱动，不是任务）
- 从 NPC 回答里记住"哪里有客栈"
- 睡失败也学习（这里不能睡）
"""
import sys, re, time, json
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.core.paths import MUD

BED_WORDS = ("客栈", "厢房", "客房", "旅店", "床", "炕", "卧房")

def _map():
    try: return json.load(open(MUD + "/map.json", encoding="utf-8"))
    except Exception: return {}

def bed_here(state):
    s = str((state.get("location") or "")) + " " + str(state.get("desc") or "") + " " + str(state.get("screen") or "")[:200]
    return any(w in s for w in BED_WORDS)

def known_beds():
    try:
        from aqi.mind import navigation as nav
        out = list((nav.learned() or {}).get("sleep") or [])
    except Exception:
        out = []
    for name, r in (_map().get("rooms") or {}).items():
        if any(w in str(name) or w in str(r.get("desc") or "") for w in BED_WORDS):
            if name not in out: out.append(name)
    return out

def ensure_intention(state, world):
    if (world.get("drives", {}).get("困") or 0) < 0.85: return None
    if bed_here(state): return None
    if known_beds(): return None
    try:
        from aqi.mind import intentions as I
        for it in I.all():
            if it.get("status") == "active" and "睡" in it.get("goal", ""): return it
        return I.add("找个地方睡", why="困得撑不住了，得找床", ttl=6 * 3600)
    except Exception:
        return None

def note_sleep_result(ok, out, loc):
    out = str(out or "")
    try:
        from aqi.mind import navigation as nav
        if ok and any(k in out for k in ("睡", "醒来", "一觉", "休息")):
            nav.learn("sleep", loc)
            return "learned"
    except Exception:
        pass
    try:
        from aqi.memory import lessons as ls
        if not ok and any(k in out for k in ("不能睡", "不是睡", "睡不着", "这里不是")):
            ls.record("sleep", out, loc)
    except Exception:
        pass
    return ""

def learn_from_text(text):
    """NPC/告示里出现"客栈/厢房/睡" + 已知房间名 → 记住那是能睡的地方。"""
    t = str(text or "")
    if not any(w in t for w in BED_WORDS): return None
    for name in (_map().get("rooms") or {}):
        if name and name in t:
            try:
                from aqi.mind import navigation as nav
                nav.learn("sleep", name)
                return name
            except Exception:
                pass
    return None
