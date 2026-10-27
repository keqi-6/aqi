"""人物卡：态度与温度，温度随时间向中性衰减（抄 projectBEA 的 people 表）。"""
import json, os, time

PATH = "/opt/qqbot/mud/people.json"
HALF_LIFE = 7 * 86400.0   # 温度半衰期 7 天

def _load():
    try: return json.load(open(PATH, encoding="utf-8"))
    except Exception: return {}

def _save(d):
    json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def get(uid):
    d = _load(); p = d.get(str(uid))
    if not p: return None
    dt = time.time() - p.get("warmth_at", 0)
    p["warmth"] = p.get("warmth", 0.0) * (0.5 ** (dt / HALF_LIFE))
    return p

def touch(uid, name="", warmth=0.0, attitude=None):
    d = _load(); p = d.setdefault(str(uid), {"name": (name or ""), "warmth": 0.0,
                                            "attitude": "", "warmth_at": time.time(),
                                            "count": 0})
    p["warmth"] = p.get("warmth", 0.0) * (0.5 ** ((time.time() - p.get("warmth_at", time.time())) / HALF_LIFE)) + warmth
    p["warmth"] = max(-1.0, min(1.0, p["warmth"]))
    p["warmth_at"] = time.time()
    p["count"] = p.get("count", 0) + 1
    if name and str(name).strip():
        p["name"] = str(name).strip()
    if attitude: p["attitude"] = attitude
    _save(d)
    return p

def describe(uid):
    p = get(uid)
    if not p: return ""
    w = p["warmth"]
    tier = "亲近" if w > 0.5 else ("熟" if w > 0.15 else ("一般" if w > -0.2 else "疏远"))
    return f"{p.get('name','') or uid}：关系{tier}（温度 {w:.2f}，聊过 {p.get('count',0)} 次）"
