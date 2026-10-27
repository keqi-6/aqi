"""角色卡：她的"现在是什么样的人"。可被经历改写，也可被人工编辑。
分三层：core（不易变）/ grown（长出来的：性子、习惯、规矩、牵挂）/ chapter（这一章）。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "card"
DEFAULT = {
    "core": {"name": "阿栖", "identity": "一个在江湖里自己讨生活的女侠，也活在 QQ 群里",
             "voice": "半文半白，话少，句末一般不加句号"},
    "grown": {"traits": [], "habits": [], "rules": [], "bonds": []},
    "chapter": "",
    "updated": 0,
}

def load():
    d = runtime.load(KEY, None)
    if not d:
        runtime.save(KEY, DEFAULT); return dict(DEFAULT)
    for k, v in DEFAULT.items():
        d.setdefault(k, v)
    d["grown"] = {**DEFAULT["grown"], **(d.get("grown") or {})}
    return d

def save(d):
    d["updated"] = time.time()
    runtime.save(KEY, d)

def add(kind, text, cap=8):
    text = str(text).strip()[:60]
    if not text: return None
    d = load(); arr = d["grown"].setdefault(kind, [])
    if text in arr: return None
    arr.append(text)
    d["grown"][kind] = arr[-cap:]
    save(d); return text

def summary(n=3):
    d = load(); g = d.get("grown") or {}
    parts = []
    if d.get("chapter"): parts.append("这一章：" + d["chapter"])
    if g.get("traits"): parts.append("性子：" + "；".join(g["traits"][-n:]))
    if g.get("habits"): parts.append("习惯：" + "；".join(g["habits"][-n:]))
    if g.get("rules"): parts.append("规矩：" + "；".join(g["rules"][-2:]))
    if g.get("bonds"): parts.append("牵挂：" + "；".join(g["bonds"][-2:]))
    return "\n".join(parts)

def merge_delta(delta):
    """夜间反思给的变化：{traits:[],habits:[],rules:[],bonds:[],chapter:""}"""
    if not isinstance(delta, dict): return load()
    for k in ("traits", "habits", "rules", "bonds"):
        for x in (delta.get(k) or [])[:2]:
            try: add(k, x)
            except Exception: pass
    if delta.get("chapter"):
        d = load(); d["chapter"] = str(delta["chapter"])[:20]; save(d)
    return load()

if __name__ == "__main__":
    print(summary())
