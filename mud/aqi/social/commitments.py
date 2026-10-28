"""承诺记忆：她答应过什么，别忘了。
- 从她发出的消息里抽取"我帮你/回头/明天/去看看"这类承诺
- 未完成的持续注入；过期/被兑现后关闭
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "commitments"

def load(): return runtime.load(KEY, [])

def add(what, to="", when="", source=""):
    what = str(what or "").strip()
    if not what: return None
    d = load()
    for c in d:
        if c.get("what") == what and c.get("status") == "open": return c
    c = {"id": str(int(time.time() * 1000))[-8:], "what": what[:80], "to": str(to)[:30],
         "when": str(when)[:30], "source": str(source)[:60], "ts": time.time(), "status": "open"}
    d.append(c); runtime.save(KEY, d[-20:])
    return c

def open_items():
    d = load(); now = time.time()
    keep = []
    for c in d:
        if c.get("status") == "open" and now - float(c.get("ts", 0)) < 7 * 86400:
            keep.append(c)
    if len(keep) != len(d): runtime.save(KEY, keep)
    return keep

def close(cid, why=""):
    d = load()
    for c in d:
        if c.get("id") == cid:
            c["status"] = "done"; c["done_note"] = why[:60]; c["done_ts"] = time.time()
    runtime.save(KEY, d)

def extract(text, who=""):
    t = str(text or "").strip()
    if not t: return None
    try:
        from aqi.mind import understand
        out = understand.parse("commitment", t, {}, {})
        if out and out.get("has") and out.get("what"):
            return add(out["what"], out.get("to") or who, out.get("when") or "", t[:60])
    except Exception:
        pass
    return None

def brief(n=3):
    items = open_items()[:n]
    if not items: return ""
    return "；".join((c.get("what") or "") + ("（" + c["when"] + "）" if c.get("when") else "") for c in items)
