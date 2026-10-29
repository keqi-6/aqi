"""动作后的上下文学习：地图、成长、衣着、可执行性、钱、商店、知识、好感、预测、习惯。"""
import re, time

def learn_context(world, st, before, ok, what, cmds, allout, loc, reg=None):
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
        growth.note(allout, st, world)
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
        for c in (cmds or []):
            c0 = str(c).strip()
            if not c0.lower().startswith("buy "):
                continue
            item = c0.split(maxsplit=1)[1][:30]
            txt = str(allout or "")
            if (not ok) or ("你想买什么" in txt) or ("没有" in txt and "卖" in txt):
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
            elif re.search(r"什么？|没有|不能|不行", allout or ""):
                knowledge.contradict(key, (allout or "")[:40])
    except Exception:
        pass
    try:
        if reg is not None:
            reg.dispatch("on_action", reg.ctx,
                         {"cmd": what, "pre": st.get("hp_num") or {},
                          "post": before.get("hp_num") or {},
                          "moved": bool(st.get("location") and loc and st.get("location") != loc)},
                         {"raw": allout or ""}, before, loc, ok)
    except Exception:
        pass
    try:
        cmd0 = (cmds[0] if cmds else "").strip()
        if ok and cmd0.lower().startswith("ask "):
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
        predict.update(world, cmd, st, before)
        hp = before.get("hp_num") or {}
        apv = appraise.outcome(ok, what, allout, st, world, cmds=cmds, source="mud")
        appraise.apply(apv)
        if num(hp, "food") < 15 or num(hp, "water") < 15:
            affect.feel("fear", 0.10, "身体撑不住")
        if world.get("dead"):
            affect.feel("panic", 0.4, "死过一次")
    except Exception:
        pass
    try:
        if ok and len(cmds or []) == 1:
            from aqi.mind import habits
            c0 = str(cmds[0]).lower()
            if any(c0.startswith(x) for x in ("fill", "drink", "eat", "get", "list", "sleep")):
                habits.learn(cmds[0], before, world)
    except Exception:
        pass
