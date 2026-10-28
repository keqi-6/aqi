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
FAIL = ("对不起", "啥也不知道", "听不懂人话", "没有这样", "不知道", "不清楚", "别问我", "什么？",
        "无可奉告", "不感兴趣", "没听说", "问别人", "闲谈", "耸了耸肩", "很抱歉", "不清楚")
ABSENT = ("这里没有这个人", "没有这个人", "找不到这个人", "此地没有")
BUSY = ("正忙", "没理你", "没有理", "没空", "顾不上", "改天", "没有回答", "没有反应", "沉默不语")

def load():
    return runtime.load(KEY, {})

def save(d):
    runtime.save(KEY, d)

def _response_body(out):
    """去掉命令回显和"你向X打听"这种过程句，只留 NPC 的回答。"""
    keep = []
    for l in str(out or "").splitlines():
        t = l.strip()
        if not t or t.startswith((">>>", ">")): continue
        if t.startswith("你向") or t.startswith("你问"): continue
        keep.append(t)
    return "\n".join(keep)

def _substantive(text):
    """有没有可验证的信息：地点、方向、人、条件、数字。"""
    t = str(text or "").strip()
    if len(t) < 8: return False
    try:
        import json, os
        m = json.load(open(os.path.join(os.environ.get("AQI_MUD", "/opt/qqbot/mud"), "map.json"), encoding="utf-8"))
        rooms = [r for r in (m.get("rooms") or {}) if len(r) >= 2]
    except Exception:
        rooms = []
    if any(r in t for r in rooms): return True
    if re.search(r"(north|south|east|west|up|down|东|南|西|北|左|右)", t): return True
    if re.search(r"(你|他|她).{0,6}(去|到|找|问|在|是|有|可以|需要|得|听说|据说)", t): return True
    if re.search(r"(在|去|找|问)[^，。；]{2,}", t): return True
    return False

def parse(npc, topic, out):
    out = str(out or ""); topic = str(topic or "").strip()
    if not topic: return None
    d = load(); p = d.setdefault(str(npc), {"topics": [], "tried": [], "ts": 0})
    p["ts"] = time.time(); p.setdefault("topics", []); p.setdefault("tried", [])
    p.setdefault("attempts", {})
    p["attempts"][topic] = int(p["attempts"].get(topic, 0)) + 1
    p.setdefault("last", {})
    if topic not in p["tried"]: p["tried"].append(topic)
    raw = str(out or "")
    body = _response_body(out)
    # 人不在场：不要把这个话题记成“问过”，否则以后会跳过
    if any(k in raw for k in ABSENT):
        return {"topic": topic, "ok": False, "reason": "对象不在场"}
    if any(k in raw for k in BUSY):
        return {"topic": topic, "ok": False, "reason": "对方没空/没回应"}
    # 拒绝/敷衍：不算问到
    if any(k in body for k in FAIL):
        p["last"][topic] = {"ok": False, "reason": "拒绝/敷衍"}
        d[str(npc)] = p; save(d); return {"topic": topic, "ok": False, "reason": "拒绝/敷衍"}
    # 有实质信息才算问到；否则只记住"问过"
    if _substantive(body):
        if topic not in p["topics"]: p["topics"].append(topic)
        d[str(npc)] = p; save(d); return {"topic": topic, "ok": True, "evidence": body[:80]}
    p["last"][topic] = {"ok": False, "reason": "没有可验证信息"}
    d[str(npc)] = p; save(d); return {"topic": topic, "ok": False, "reason": "没有可验证信息"}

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


def retryable(npc, topic):
    """只给未成功、且重试次数 <1 的 topic 一次机会；旧数据 attempts=0。"""
    p = load().get(str(npc)) or {}
    topic = str(topic or "").strip()
    if not topic or topic in (p.get("topics") or []):
        return False
    return int((p.get("attempts") or {}).get(topic, 0)) < 1

def known(npc):
    return bool(topics(npc))
