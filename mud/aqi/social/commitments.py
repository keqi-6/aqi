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

_NON = ("动身", "走了", "我去了", "回来再", "再聊", "回见", "先这样", "去去就回", "待会说", "回头聊")

def add(what, to="", when="", source="", meta=None):
    what = str(what or "").strip()
    if not what or len(what) <= 3 or what in _NON or any(x in what for x in _NON): return None
    d = load()
    for c in d:
        if c.get("what") == what and c.get("status") == "open":
            c.setdefault("meta", {}).update(meta or {})
            runtime.save(KEY, d)
            return c
    c = {"id": str(int(time.time() * 1000))[-8:], "what": what[:80], "kw": keywords(what), "to": str(to)[:30],
         "when": str(when)[:30], "source": str(source)[:60], "ts": time.time(), "status": "open",
         "meta": dict(meta or {})}
    try:
        from aqi.mind import intentions as I
        c["intent_goal"] = "答应：" + what[:30]
        _it = I.add(c["intent_goal"], why="我答应过" + (("：" + to) if to else ""), ttl=3 * 86400, source="promise", kind="social")
        if _it: c["intent_id"] = _it["id"]
    except Exception:
        pass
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

def _verify(c, evidence):
    """关键词命中后再让语义层判断：真的兑现了吗？"""
    try:
        from aqi.mind import understand
        out = understand.parse("commit_done",
                               "承诺：" + str(c.get("what") or "") + "\n证据：" + str(evidence or ""), {}, {})
        if out:
            return bool(out.get("done")) and float(out.get("confidence") or 0) >= 0.5
    except Exception:
        pass
    return True  # 模型不可用时退回关键词

def match_action(cmds, loc=""):
    """动作/地点里出现承诺关键词 → 语义确认后兑现。"""
    text = " ".join([str(loc or "")] + [str(c) for c in (cmds or [])])
    hit = []
    for c in open_items():
        kw = c.get("kw") or keywords(c.get("what", ""))
        if kw and kw in text and _verify(c, text):
            close(c["id"], "做了：" + str(loc or "")[:20], source="mud"); hit.append(c)
    return hit

def check_message(text):
    """她在群里回的话里提到答应的事，也算兑现。"""
    t = str(text or "")
    hit = []
    for c in open_items():
        kw = c.get("kw") or keywords(c.get("what", ""))
        if kw and kw in t and _verify(c, t):
            close(c["id"], "回复里提到", source="qq"); hit.append(c)
    return hit

def expire_open(days=7):
    d = load(); now = time.time(); lost = []
    for c in d:
        if c.get("status") == "open" and now - float(c.get("ts", 0)) > days * 86400:
            c["status"] = "lost"; lost.append(c)
            try:
                from aqi.social import affect
                affect.feel("panic", 0.06, "答应的事没做到")
                from aqi.memory import memories
                memories.remember("我答应了「" + str(c.get("what"))[:40] + "」，但一直没做到", 0.55, kind="promise", world="qq")
            except Exception:
                pass
            try:
                from aqi.mind import intentions as I
                for it in I.all():
                    if it.get("status") == "active" and it.get("goal") == c.get("intent_goal"):
                        I.fail(it["id"], "承诺没兑现", "ability")
            except Exception:
                pass
    if lost: runtime.save(KEY, d)
    return lost

def close(cid, why="", source="mud"):
    d = load(); hit = None
    for c in d:
        if c.get("id") == cid:
            c["status"] = "done"; c["done_note"] = why[:60]; c["done_ts"] = time.time(); hit = c
    if not hit: return None
    runtime.save(KEY, d)
    try:
        from aqi.mind import intentions as I
        for it in I.all():
            if it.get("status") == "active" and (it.get("id") == hit.get("intent_id") or it.get("goal") == hit.get("intent_goal")):
                I.complete(it["id"], "承诺有进展"); break
    except Exception:
        pass
    meta = hit.get("meta") or {}
    if meta:
        try:
            import bus
            bus.push(source, "commitment_done", "兑现承诺：" + str(hit.get("what") or ""),
                     who="", type="commitment", commitment_id=hit.get("id"),
                     refs=meta.get("refs") or None,
                     group_id=meta.get("group_id") or None,
                     visibility=meta.get("visibility") or None)
        except Exception:
            pass
        try:
            from aqi.memory import facade
            facade.remember_event(
                "兑现承诺：" + str(hit.get("what") or ""),
                world=("mud" if source == "mud" else "qq"),
                source="commitment", importance=0.6, kind="promise_done",
                refs=meta.get("refs") or None,
                meta={"commitment_id": hit.get("id"), "evidence": str(why)[:80],
                      "group_id": meta.get("group_id"), "visibility": meta.get("visibility")})
        except Exception:
            pass
    return hit

def extract(text, who="", meta=None):
    t = str(text or "").strip()
    if not t: return None
    try:
        from aqi.mind import understand
        out = understand.parse("commitment", t, {}, {})
        if out and out.get("has") and out.get("what") and out.get("concrete", True):
            return add(out["what"], out.get("to") or who, out.get("when") or "", t[:60], meta=meta)
    except Exception:
        pass
    return None

def brief(n=3):
    items = open_items()[:n]
    if not items: return ""
    return "；".join((c.get("what") or "") + ("（" + c["when"] + "）" if c.get("when") else "") for c in items)
