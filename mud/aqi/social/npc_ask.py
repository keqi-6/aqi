"""问 NPC：靠试错学，不靠隐藏指令。
- 第一次对某 NPC 试几个常见话题（任务/拜师/客栈/水/吃的）
- 有回答 → 记住这个话题有效；说"不知道/对不起" → 记住无效，不再重复
- 之后只问它真答过的话题
"""
import sys, re, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "npc_topics"
PLAUSIBLE = ["任务", "拜师", "客栈", "水", "吃的", "路"]
FAIL = ("对不起", "啥也不知道", "听不懂人话", "没有这样", "不知道", "不清楚", "别问我", "什么？")

def load():
    return runtime.load(KEY, {})

def save(d):
    runtime.save(KEY, d)

def parse(npc, topic, out):
    out = str(out or ""); topic = str(topic or "").strip()
    if not topic: return None
    d = load(); p = d.setdefault(str(npc), {"topics": [], "tried": [], "ts": 0})
    p["ts"] = time.time(); p.setdefault("topics", []); p.setdefault("tried", [])
    if topic not in p["tried"]: p["tried"].append(topic)
    # 失败语气：没有实质回答
    if any(k in out for k in FAIL) and len(out.strip()) < 60:
        d[str(npc)] = p; save(d); return {"topic": topic, "ok": False}
    # 有回答（不是拒绝），记住话题
    if topic not in p["topics"]: p["topics"].append(topic)
    d[str(npc)] = p; save(d); return {"topic": topic, "ok": True}

def topics(npc):
    return (load().get(str(npc)) or {}).get("topics") or []

def next_topics(npc):
    """先问已经有效的；没有就试一个没试过的常见话题。"""
    p = load().get(str(npc)) or {}
    valid = p.get("topics") or []
    if valid: return valid[:1]
    tried = set(p.get("tried") or [])
    for t in PLAUSIBLE:
        if t not in tried: return [t]
    return []

def tried(npc):
    return (load().get(str(npc)) or {}).get("tried") or []

def known(npc):
    return bool(topics(npc))
