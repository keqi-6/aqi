"""地点感知：房间属性由 LLM 读描述/回显判断，程序只存结论与证据。

一手：pkuxkx 的 `feature/liquid.c` 只认房间 `resource/water`；名字里的
“溪/河/桥/谷”不说明任何事。
规则：程序只做生命周期（何时感知、同回显不重复），含义交给语义层。
"""
import hashlib

SIG = "place_sense_sig"
KINDS = ("water", "food", "sleep", "shop")
MIN_CONF = 0.5


def _sig(room, raw):
    h = hashlib.md5(str(raw or "")[:600].encode("utf-8", "ignore")).hexdigest()[:12]
    return f"{room}|{h}"


def sense(world, st, raw=""):
    """对当前房间做一次感知；同房间同回显不重复调用 LLM。"""
    st = st or {}
    room = str(st.get("location") or "").strip()
    text = str(raw or st.get("raw") or st.get("screen") or "").strip()
    if not room or len(text) < 20:
        return None
    sig = _sig(room, text)
    if (world or {}).get(SIG) == sig:
        return None
    from aqi.mind import understand
    u = understand.parse("place", text, st, world)
    if not u:
        return None
    world[SIG] = sig
    out = {}
    for kind in KINDS:
        item = u.get(kind) or {}
        if not item.get("known"):
            continue
        try:
            conf = float(item.get("confidence") or 0)
        except Exception:
            conf = 0.0
        if conf < MIN_CONF:
            continue
        ev = str(item.get("evidence") or "")[:120]
        # 防幻觉：引用的原文必须真的出现在回显里；没有依据不写
        if not ev or ev not in text:
            continue
        from aqi.world import places
        if kind == "water" and places.denied("water", room):
            continue  # 协议已经证明这里没水，LLM 再判也不覆盖
        extra = {"how": item.get("how") or "", "what": item.get("what") or "",
                 "needs_money": bool(item.get("needs_money"))}
        places.learn(kind, room, source="suspect", conf=conf, evidence=ev, extra=extra)
        out[kind] = {"confidence": conf, "evidence": ev, **extra}
    return out or None
