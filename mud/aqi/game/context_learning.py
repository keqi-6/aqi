"""动作后的上下文学习：地图、成长、衣着、可执行性、钱、商店、知识、好感、预测、习惯。"""
import re, time

def social_input(world, st, after, what, cmds, rows):
    """只捕获社会评价真正使用的输入；不保存第二份游戏事实。"""
    from aqi.mind import appraise, predict
    from aqi.core.num import num
    known = bool(rows) and all(r["known"] for r in rows)
    frozen = appraise.snapshot(what, world) if known else None
    if known and len(rows) == 1:
        frozen["surprise"] = round(predict.surprise(cmds[0] if cmds else what, st, after)[0], 2)
    hp = after.get("hp_num") or {}
    return {"known": known, "ok": known and all(r["ok"] for r in rows),
            "what": what, "cmds": list(cmds or []), "appraisal": frozen,
            "body_low": bool(after.get("body_fresh") and any(
                hp.get(k) is not None and num(hp, k) < 15 for k in ("food", "water")))}


def social_ops(known, ok, what, cmds, appraisal, body_low):
    """使用已固定的输入，复用原评价算法；不读当前目标或身体。"""
    from aqi.mind import appraise
    ops = []
    cmd0 = (cmds[0] if cmds else "").strip()
    if ok and cmd0.lower().startswith("ask "):
        npc = cmd0.split()[1] if len(cmd0.split()) > 1 else ""
        if npc:
            ops.append({"op": "person", "args": {"uid": npc, "name": npc,
                        "warmth": 0.015, "trust": 0.01, "note": f"问过{npc}"}})
    if known:
        apv = appraise.outcome(ok, what, "", {}, {}, cmds=cmds, source="mud", frozen=appraisal)
        for k, v in (apv.get("emotions") or {}).items():
            if v:
                ops.append({"op": "feel", "args": {"system": k, "delta": v,
                                                       "why": apv.get("why", "")}})
        ops.append({"op": "affect", "args": {
            "dv": 0.03 if apv["dims"]["一致"] > 0 else -0.03,
            "da": 0.02, "why": apv.get("why", "")}})
        ops.append({"op": "appraisal", "args": apv})
    if body_low:
        ops.append({"op": "feel", "args": {"system": "fear", "delta": 0.10,
                                               "why": "身体撑不住"}})
    return ops


def learn_context(world, st, before, ok, what, cmds, allout, loc, reg=None, results=None):
    from aqi.core import runtime
    from aqi.game.result import learning_results
    rows = learning_results(cmds, results, ok=ok, raw=allout, loc=loc)
    known = bool(rows) and all(r["known"] for r in rows)
    ok = known and all(r["ok"] for r in rows)
    if runtime.database_states():
        from aqi.game.events import remember_social_context
        remember_social_context(world, st, before, what, cmds, allout, loc, reg, rows)
    from aqi.body import parse as gparse
    if any(str(c).strip().lower().split()[0:1] == ["localmaps"] for c in (cmds or [])):
        world["localmaps_raw"] = (allout or "")[-2000:]
        world["localmaps_ts"] = time.time()
        try:
            from aqi.mind import worldmap
            world["localmap_learned"] = worldmap.learn_localmap(allout or "")
        except Exception:
            pass
    try:
        from aqi.mind import growth
        growth.note(allout, st, world, results=rows)
    except Exception:
        pass
    try:
        c0 = [str(x).lower() for x in (cmds or [])]
        if any(x.startswith("wear") for x in c0) and ok:
            world["dressed"] = True
        if any(x.startswith("remove") for x in c0) and ok:
            world["dressed"] = False
    except Exception:
        pass
    try:
        from aqi.mind import affordance
        affordance.learn(before.get("location") or st.get("location") or "", allout or "")
    except Exception:
        pass
    try:
        if gparse.money_flags(allout or "").get("broke"):
            world["broke"] = True
    except Exception:
        pass
    try:
        from aqi.mind import worldmap
        world["shop_memory"] = worldmap.get_shop(st.get("location") or "")
    except Exception:
        world["shop_memory"] = []
    try:
        shop = gparse.shop(allout or "")
        if not shop and any(str(c).lower().startswith("list") for c in (cmds or [])):
            try:
                from aqi.mind import understand
                su = understand.parse("shop", allout, st, world)
                if su:
                    shop = su.get("items") or []
            except Exception:
                pass
        if shop:
            world["shop"] = shop
            try:
                from aqi.mind import worldmap
                worldmap.record_shop(st.get("location") or "", shop)
            except Exception:
                pass
        # 买失败：记录店/物品/回显，下次先换店或 list，不重复盲买
        for r in rows:
            c0 = str(r["cmd"]).strip()
            if not c0.lower().startswith("buy "):
                continue
            item = c0.split(maxsplit=1)[1][:30]
            txt = str(r.get("raw") or "")
            if r["known"] and not r["ok"]:
                world.setdefault("shop_fail", [])
                world["shop_fail"] = (world["shop_fail"] + [{
                    "room": st.get("location") or loc or "", "item": item,
                    "why": txt[:50], "ts": time.time()}])[-6:]
                world["shop"] = []
                break
    except Exception:
        pass
    try:
        from aqi.memory import knowledge
        h = (world.get("kb_hints") or [None])[0]
        if h:
            key = str(h)[:14]
            if ok:
                knowledge.confirm(key)
            elif known and re.search(r"什么？|没有|不能|不行", allout or ""):
                knowledge.contradict(key, (allout or "")[:40])
    except Exception:
        pass
    try:
        if reg is not None and known:
            reg.dispatch("on_action", reg.ctx,
                         {"cmd": what, "pre": st.get("hp_num") or {},
                          "post": before.get("hp_num") or {},
                          "events": rows,
                          "moved": bool(st.get("location") and loc and st.get("location") != loc)},
                         {"raw": allout or ""}, before, loc, ok)
    except Exception:
        pass
    try:
        cmd0 = (cmds[0] if cmds else "").strip()
        if not runtime.database_states() and ok and cmd0.lower().startswith("ask "):
            npc = cmd0.split()[1] if len(cmd0.split()) > 1 else ""
            if npc:
                from aqi.social import people
                people.touch(npc, npc, warmth=0.015, trust=0.01, note=f"问过{npc}")
    except Exception:
        pass
    try:
        from aqi.mind import predict, appraise
        from aqi.social import affect
        from aqi.core.num import num
        cmd = cmds[0] if cmds else what
        if known and len(rows) == 1:
            predict.update(world, cmd, st, before)
        hp = before.get("hp_num") or {}
        body_low = before.get("body_fresh") and any(
                hp.get(k) is not None and num(hp, k) < 15 for k in ("food", "water"))
        if not runtime.database_states():
            if known:
                apv = appraise.outcome(ok, what, allout, st, world, cmds=cmds, source="mud")
                appraise.apply(apv)
            if body_low:
                affect.feel("fear", 0.10, "身体撑不住")
        # 死亡的当次情绪由上面的 growth.note 处理，不用旧 dead 标志重复加。
    except Exception as error:
        if runtime.database_states():
            from aqi.core import presence
            raise presence.RunStopped("storage_fault", type(error).__name__) from error
    try:
        if ok and len(cmds or []) == 1:
            from aqi.mind import habits
            c0 = str(cmds[0]).lower()
            if any(c0.startswith(x) for x in ("fill", "drink", "eat", "get", "list", "sleep")):
                habits.learn(cmds[0], before, world)
    except Exception:
        pass
