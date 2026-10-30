"""承诺记忆：她答应过什么，别忘了。

承诺是 intentions（kind=promise）的一个视图：不再单独维护 commitments.json。
- 从她发出的消息里抽取"我帮你/回头/明天/去看看"这类承诺
- 未完成的持续注入；过期/被兑现后关闭
"""
import sys
import time
from aqi.memory import facade

sys.path.insert(0, "/opt/qqbot/mud")

STOP = set("的了是我你他她它这那有和与就不都也还很更最一个些什么怎么可以回头帮你看看去来到在过说吧呢啊")

_NON = ("动身", "走了", "我去了", "回来再", "再聊", "回见", "先这样", "去去就回", "待会说", "回头聊")


def keywords(what):
    t = "".join(ch for ch in str(what or "") if ch not in STOP and ch.strip())
    return t[:20]


def _intents():
    from aqi.mind import intentions as I
    # M16/P1-5：承诺的真相是 promise 子对象；历史数据/迁移可能把 kind
    # 写成 other，不能因此让“答应过”消失（8664 就是这样丢掉交剑承诺的）。
    return [it for it in I.all()
            if it.get("kind") == "promise" or it.get("promise")]


def _as_commitment(it):
    p = dict(it.get("promise") or {})
    what = p.get("what") or str(it.get("goal") or "").replace("答应：", "")
    # M16/P1-5：intent 的 status 是生命周期真相源；promise.status 只是
    # 视图字段。若 intent 已 forgotten/done，不能因为 promise.status 还是
    # open 就继续显示“答应过”。
    _ist = str(it.get("status") or "")
    _pst = str(p.get("status") or "")
    if _ist and _ist != "active":
        _status = "done" if _pst == "done" else "forgotten"
    else:
        _status = _pst or ("open" if _ist == "active" else "done")
    return {"id": str(it.get("id")), "what": what,
            "kw": p.get("kw") or keywords(what),
            "to": p.get("to", ""), "when": p.get("when", ""),
            "source": p.get("source", ""),
            "ts": p.get("ts") or it.get("created") or 0,
            "status": _status,
            "done_note": p.get("done_note", ""),
            "meta": p.get("meta") or {},
            "intent_id": it.get("id"), "intent_goal": it.get("goal")}


def load():
    return [_as_commitment(it) for it in _intents()]


def open_items():
    now = time.time()
    return [c for c in load()
            if c.get("status") == "open" and now - float(c.get("ts") or 0) < 7 * 86400]


def _find(cid):
    for it in _intents():
        if str(it.get("id")) == str(cid):
            return it
    return None


def add(what, to="", when="", source="", meta=None):
    what = str(what or "").strip()
    if not what or len(what) <= 3 or what in _NON or any(x in what for x in _NON):
        return None
    for c in load():
        if c.get("what") == what and c.get("status") == "open":
            return c
    from aqi.mind import intentions as I
    goal = "答应：" + what[:30]
    it = I.add(goal, why="我答应过" + (("：" + str(to)) if to else ""),
               ttl=3 * 86400, source="promise", kind="promise")
    if not it:
        return None
    it["promise"] = {"what": what[:80], "kw": keywords(what),
                     "to": str(to)[:30], "when": str(when)[:30],
                     "source": str(source)[:60], "ts": time.time(),
                     "status": "open", "meta": dict(meta or {})}
    I.save([it])
    try:
        import wake
        wake.request("promise:" + str(it.get("id") or ""), priority=True)
    except Exception:
        pass
    return _as_commitment(it)


def _verify(c, evidence):
    """关键词命中后再让语义层判断：真的兑现了吗？"""
    try:
        from aqi.mind import understand
        out = understand.parse("commit_done",
                               "承诺：" + str(c.get("what") or "") + "\n证据：" + str(evidence or ""),
                               {}, {})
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
            close(c["id"], "做了：" + str(loc or "")[:20], source="mud")
            hit.append(c)
    return hit


def check_message(text):
    """她在群里回的话里提到答应的事，也算兑现。"""
    t = str(text or "")
    hit = []
    for c in open_items():
        kw = c.get("kw") or keywords(c.get("what", ""))
        if kw and kw in t and _verify(c, t):
            close(c["id"], "回复里提到", source="qq")
            hit.append(c)
    return hit


def _emit_done(c, why, source):
    from aqi.mind import intentions as I
    meta = c.get("meta") or {}
    if meta:
        try:
            import bus
            bus.push(source, "commitment_done", "兑现承诺：" + str(c.get("what") or ""),
                     who="", type="commitment", commitment_id=c.get("id"),
                     refs=meta.get("refs") or None,
                     group_id=meta.get("group_id") or None,
                     visibility=meta.get("visibility") or None)
        except Exception:
            pass
        try:
            facade.remember_event(
                "兑现承诺：" + str(c.get("what") or ""),
                world=("mud" if source == "mud" else "qq"),
                source="commitment", importance=0.6, kind="promise_done",
                refs=meta.get("refs") or None,
                meta={"commitment_id": c.get("id"), "evidence": str(why)[:80],
                      "group_id": meta.get("group_id"), "visibility": meta.get("visibility")})
        except Exception:
            pass


def expire_open(days=7):
    now = time.time()
    lost = []
    from aqi.mind import intentions as I
    for it in _intents():
        p = dict(it.get("promise") or {})
        if p.get("status") != "open":
            continue
        if now - float(p.get("ts") or 0) <= days * 86400:
            continue
        p["status"] = "lost"
        it["promise"] = p
        I.save([it])
        I.fail(it["id"], "承诺没兑现", "ability")
        c = _as_commitment(it)
        lost.append(c)
        try:
            from aqi.social import affect
            affect.feel("panic", 0.06, "答应的事没做到")
            from aqi.memory import memories
            memories.remember("我答应了「" + str(c.get("what"))[:40] + "」，但一直没做到",
                              0.55, kind="promise", world="qq")
        except Exception:
            pass
    return lost


def close(cid, why="", source="mud"):
    it = _find(cid)
    if not it:
        return None
    from aqi.mind import intentions as I
    p = dict(it.get("promise") or {})
    p.update({"status": "done", "done_note": str(why)[:60], "done_ts": time.time()})
    it["promise"] = p
    I.save([it])
    I.complete(it["id"], "承诺有进展")
    c = _as_commitment(it)
    _emit_done(c, why, source)
    return c


def extract(text, who="", meta=None):
    t = str(text or "").strip()
    if not t:
        return None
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
    if not items:
        return ""
    return "；".join((c.get("what") or "") + ("（" + c["when"] + "）" if c.get("when") else "")
                    for c in items)
