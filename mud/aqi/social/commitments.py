"""承诺记忆：她答应过什么，别忘了。
- 从她发出的消息里抽取"我帮你/回头/明天/去看看"这类承诺
- 未完成的持续注入；过期/被兑现后关闭
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "commitments"

def load(): return runtime.load(KEY, [])

STOP = set("的了是我你他她它这那有和与就不都也还很更最一个些什么怎么可以回头帮你看看去来到在过说吧呢啊")

def keywords(what):
    t = "".join(ch for ch in str(what or "") if ch not in STOP and ch.strip())
    return t[:20]

def add(what, to="", when="", source=""):
    what = str(what or "").strip()
    if not what: return None
    d = load()
    for c in d:
        if c.get("what") == what and c.get("status") == "open": return c
    c = {"id": str(int(time.time() * 1000))[-8:], "what": what[:80], "kw": keywords(what), "to": str(to)[:30],
         "when": str(when)[:30], "source": str(source)[:60], "ts": time.time(), "status": "open"}
    d.append(c); runtime.save(KEY, d[-20:])
    try:
        from aqi.mind import intentions as I
        I.add("答应：" + what[:30], why="我答应过" + (("：" + to) if to else ""), ttl=3 * 86400)
    except Exception:
        pass
    return c

def open_items():
    d = load(); now = time.time()
    keep = []
    for c in d:
        if c.get("status") == "open" and now - float(c.get("ts", 0)) < 7 * 86400:
            keep.append(c)
    if len(keep) != len(d): runtime.save(KEY, keep)
    return keep

def match_action(cmds, loc=""):
    """动作/地点里出现承诺关键词 → 这件事有进展。"""
    text = " ".join([str(loc or "")] + [str(c) for c in (cmds or [])])
    hit = []
    for c in open_items():
        kw = c.get("kw") or keywords(c.get("what", ""))
        if kw and kw in text:
            close(c["id"], "做了：" + str(loc or "")[:20]); hit.append(c)
    return hit

def check_message(text):
    """她在群里回的话里提到答应的事，也算兑现。"""
    t = str(text or "")
    hit = []
    for c in open_items():
        kw = c.get("kw") or keywords(c.get("what", ""))
        if kw and kw in t:
            close(c["id"], "回复里提到"); hit.append(c)
    return hit

def expire_open(days=7):
    d = load(); now = time.time(); lost = []
    for c in d:
        if c.get("status") == "open" and now - float(c.get("ts", 0)) > days * 86400:
            c["status"] = "lost"; lost.append(c)
    if lost: runtime.save(KEY, d)
    return lost

def close(cid, why=""):
    d = load()
    for c in d:
        if c.get("id") == cid:
            c["status"] = "done"; c["done_note"] = why[:60]; c["done_ts"] = time.time()
    runtime.save(KEY, d)
    try:
        from aqi.mind import intentions as I
        for it in I.all():
            if it.get("status") == "active" and it.get("goal", "").startswith("答应："):
                I.complete(it["id"], "承诺有进展"); break
    except Exception:
        pass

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
