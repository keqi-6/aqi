"""教训：在哪、做什么、为什么不行。下次同地同类动作降权，并进上下文。
只记游戏自己给出的拒绝理由，不猜。
"""
import sys, json
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import store as S
from aqi.memory import facade

NS = "lessons"
REASONS = ["没有水源", "这里没有", "你不能", "什么？", "没有这样", "太累", "走不动",
           "喝太多", "吃不下", "已经满了", "不是这里", "进不去", "打不开"]

def _reason(out):
    t = str(out or "")
    for r in REASONS:
        if r in t: return r
    return "没成"

def record(cmd, out, loc=""):
    cmd = str(cmd or "").strip()[:30]
    if not cmd: return None
    text = f"在{loc or '那儿'}做「{cmd}」不行：{_reason(out)}"
    return facade.put(NS, text, kind=cmd, meta={"cmd": cmd, "loc": loc, "reason": _reason(out)},
                 importance=0.45, world="mud")

def warn(cmd, loc=""):
    """同一地点、同一类动作失败过几次。"""
    c = str(cmd or "").split()[0].lower()
    n = 0; why = ""
    try:
        import sqlite3
        conn = sqlite3.connect(S.DB)
        rows = conn.execute("SELECT meta FROM docs WHERE ns=? AND status='active' ORDER BY updated DESC LIMIT 40", (NS,)).fetchall()
        conn.close()
        for (m,) in rows:
            try: d = json.loads(m or "{}")
            except Exception: continue
            if str(d.get("cmd", "")).split()[0].lower() != c: continue
            if loc and d.get("loc") and d["loc"] != loc: continue
            n += 1; why = d.get("reason", "")
            if n >= 3: break
    except Exception:
        pass
    return n, why

def recent(n=2):
    try:
        import sqlite3
        conn = sqlite3.connect(S.DB)
        rows = conn.execute("SELECT text FROM docs WHERE ns=? AND status='active' ORDER BY updated DESC LIMIT ?", (NS, n)).fetchall()
        conn.close()
        return [r[0] for r in rows]
    except Exception:
        return []
