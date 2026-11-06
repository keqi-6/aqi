"""人物卡：不只是温度。参考依恋/关系研究，拆成几个维度：
- warmth 温度：喜不喜欢（半衰期 7 天）
- trust 信任：靠不靠谱（被冒犯会掉）
- familiarity 熟悉：聊过多少（衰减很慢）
- weight 分量：这个人对她有多重要（少数人高）
"""
import time
from aqi.core import runtime

HALF = {"warmth": 7 * 86400.0, "trust": 14 * 86400.0, "familiarity": 60 * 86400.0, "weight": 90 * 86400.0}

def _now():
    return runtime.state_time(time.time())

def _load():
    return runtime.load("people", {})

def _save(d):
    runtime.save("people", d)

def _decay(v, dt, half):
    return v * (0.5 ** (dt / half)) if half else v

def get(uid):
    d = _load(); p = d.get(str(uid))
    if not p: return None
    dt = _now() - p.get("at", p.get("warmth_at", _now()))
    for k, half in HALF.items():
        p[k] = round(_decay(float(p.get(k, 0.0)), dt, half), 3)
    p["at"] = _now()
    return p


def display(uid):
    """对话行/记忆里「谁」的写法：有昵称用昵称，没有退回 id。

    只用昵称，不拿真名（用户 10-26 23:38；03 §4）。bus 的 who 是 sender_id，
    只用于查表，不能直接当人名写进记忆。
    """
    uid = str(uid or "")
    if not uid:
        return ""
    try:
        p = get(uid) or {}
    except Exception:
        p = {}
    return str(p.get("name") or uid)


@runtime.atomic_state
def add_fact(uid, text, key="", visibility="public", source="", refs=None):
    """给人卡加一条带作用域的事实；人卡全局，fact 不全局。"""
    text = str(text or "").strip()[:200]
    if not text:
        return None
    d = _load(); pid = str(uid)
    p = d.setdefault(pid, {"name": "", "warmth": 0.0, "trust": 0.3, "familiarity": 0.0,
                           "weight": 0.2, "notes": [], "count": 0, "at": _now()})
    facts = p.setdefault("facts", [])
    clean_key = str(key or "")
    vis = "private" if str(visibility or "") == "private" else "public"
    if any(f.get("text") == text and f.get("key") == clean_key for f in facts):
        return p
    facts.append({"text": text, "key": clean_key, "visibility": vis,
                  "source": str(source or ""), "refs": list(refs or []),
                  "ts": _now()})
    p["facts"] = facts[-30:]
    _save(d); return p


def facts_for(uid, key="", include_public=True):
    """按当前会话取 fact：同 key；可选 public；private 永不进 group。"""
    p = get(uid) or {}
    cur = str(key or "")
    out = []
    for f in (p.get("facts") or []):
        fk = str(f.get("key") or "")
        vis = str(f.get("visibility") or "public")
        if fk == cur:
            out.append(str(f.get("text") or ""))
        elif include_public and vis == "public" and not str(cur).startswith("qq:group:"):
            out.append(str(f.get("text") or ""))
    # 去重保序
    seen, uniq = set(), []
    for x in out:
        if x and x not in seen:
            seen.add(x); uniq.append(x)
    return uniq


@runtime.atomic_state
def set_summary(uid, summary):
    d = _load(); key = str(uid)
    p = d.setdefault(key, {"name": "", "warmth": 0.0, "trust": 0.3, "familiarity": 0.0,
                           "weight": 0.2, "notes": [], "count": 0, "at": _now()})
    p["summary"] = str(summary or "")[:200]; p["summary_ts"] = _now()
    _save(d); return p

def summary(uid):
    p = get(uid) or {}
    return p.get("summary") or ""

@runtime.atomic_state
def touch(uid, name="", warmth=0.0, trust=0.0, weight=0.0, note="", attitude=None):
    d = _load(); key = str(uid)
    p = d.setdefault(key, {"name": name or "", "warmth": 0.0, "trust": 0.3,
                           "familiarity": 0.0, "weight": 0.2, "notes": [], "count": 0, "at": _now()})
    dt = _now() - p.get("at", _now())
    for k, half in HALF.items():
        p[k] = _decay(float(p.get(k, 0.0)), dt, half)
    p["warmth"] = max(-1.0, min(1.0, p["warmth"] + warmth))
    p["trust"] = max(0.0, min(1.0, p["trust"] + trust))
    p["weight"] = max(0.0, min(1.0, p["weight"] + weight))
    p["familiarity"] = min(1.0, p["familiarity"] + 1.0 / (10.0 + p["count"]))
    p["count"] = p.get("count", 0) + 1
    p["at"] = _now()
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
