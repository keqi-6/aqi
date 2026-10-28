"""人物卡：不只是温度。参考依恋/关系研究，拆成几个维度：
- warmth 温度：喜不喜欢（半衰期 7 天）
- trust 信任：靠不靠谱（被冒犯会掉）
- familiarity 熟悉：聊过多少（衰减很慢）
- weight 分量：这个人对她有多重要（少数人高）
"""
import time
from aqi.core import runtime

HALF = {"warmth": 7 * 86400.0, "trust": 14 * 86400.0, "familiarity": 60 * 86400.0, "weight": 90 * 86400.0}

def _load():
    return runtime.load("people", {})

def _save(d):
    runtime.save("people", d)

def _decay(v, dt, half):
    return v * (0.5 ** (dt / half)) if half else v

def get(uid):
    d = _load(); p = d.get(str(uid))
    if not p: return None
    dt = time.time() - p.get("at", p.get("warmth_at", time.time()))
    for k, half in HALF.items():
        p[k] = round(_decay(float(p.get(k, 0.0)), dt, half), 3)
    p["at"] = time.time()
    return p

def set_summary(uid, summary):
    d = _load(); key = str(uid)
    p = d.setdefault(key, {"name": "", "warmth": 0.0, "trust": 0.3, "familiarity": 0.0,
                           "weight": 0.2, "notes": [], "count": 0, "at": time.time()})
    p["summary"] = str(summary or "")[:200]; p["summary_ts"] = time.time()
    _save(d); return p

def summary(uid):
    p = get(uid) or {}
    return p.get("summary") or ""

def touch(uid, name="", warmth=0.0, trust=0.0, weight=0.0, note="", attitude=None):
    d = _load(); key = str(uid)
    p = d.setdefault(key, {"name": name or "", "warmth": 0.0, "trust": 0.3,
                           "familiarity": 0.0, "weight": 0.2, "notes": [], "count": 0, "at": time.time()})
    dt = time.time() - p.get("at", time.time())
    for k, half in HALF.items():
        p[k] = _decay(float(p.get(k, 0.0)), dt, half)
    p["warmth"] = max(-1.0, min(1.0, p["warmth"] + warmth))
    p["trust"] = max(0.0, min(1.0, p["trust"] + trust))
    p["weight"] = max(0.0, min(1.0, p["weight"] + weight))
    p["familiarity"] = min(1.0, p["familiarity"] + 1.0 / (10.0 + p["count"]))
    p["count"] = p.get("count", 0) + 1
    p["at"] = time.time()
    if name and str(name).strip(): p["name"] = str(name).strip()
    if note: p["notes"] = (p.get("notes", []) + [str(note)[:60]])[-8:]
    if attitude: p["attitude"] = attitude
    _save(d); return p

def tier(p):
    w, t, f = p.get("warmth", 0), p.get("trust", 0), p.get("familiarity", 0)
    if w > 0.5 and t > 0.6: return "很亲近，也信得过"
    if w > 0.5: return "亲近"
    if t > 0.6: return "信得过，但不算热络"
    if f > 0.5: return "熟脸"
    if w < -0.2: return "不太对付"
    return "一般"

def top(n=2):
    d = _load()
    items = []
    for uid in d:
        p = get(uid)
        if p and p.get("warmth", 0) > 0.1:
            items.append(f"{p.get('name') or uid}（{tier(p)}）")
    return items[:n]

def describe(uid):
    p = get(uid)
    if not p: return ""
    return (f"{p.get('name') or uid}：{tier(p)}"
            f"（温度 {p['warmth']:.2f}，信任 {p.get('trust',0):.2f}，熟悉 {p.get('familiarity',0):.2f}）")

def tone(uid):
    p = get(uid)
    if not p: return "不太熟"
    base = tier(p)
    if p.get("weight", 0) > 0.6: base += "；对你有分量"
    return base

if __name__ == "__main__":
    touch("1234567890", "柯祁", warmth=0.2, trust=0.2, weight=0.4, note="陪你从零搭起来的人")
    print(describe("1234567890"))
