"""决策前刷新：环境/身体上下文、任务、QQ 听来。只读感知并写 world。"""
import time
from aqi.core.num import num

def context(st, world):
    try:
        aim_id = (world.get("aims") or [{}])[0].get("id", "")
        loc = st.get("location") or ""
        if aim_id == "water":
            from aqi.mind import route
            d1 = route.describe_steps(loc, "未明谷")
            if d1:
                world["route"] = d1 + "（溪边 fill）"
            else:
                d2 = route.describe_steps(loc, "缓坡")
                world["route"] = (d2 + "，到了再 climb down 进谷找溪水") if d2 else ""
        elif aim_id == "food":
            from aqi.mind import route
            room, dirs = route.toward_room(loc, want_items=("ye guo", "guo"))
            world["route"] = f"往{room}走：{' → '.join(dirs[:4])}" if dirs else ""
        else:
            world["route"] = ""
    except Exception:
        world["route"] = ""
    try:
        from aqi.mind import worldmap
        m = worldmap.load()
        m = worldmap.see_room(m, st.get("location"), "", st.get("exits"), st.get("room_items"), st.get("npcs"))
        worldmap.save(m)
        try:
            from aqi.mind import belief
            belief.observe("room", st.get("location"))
            for n in (st.get("npcs") or []):
                belief.observe("npc", n)
        except Exception:
            pass
    except Exception:
        pass
    try:
        hp = st.get("hp_num") or {}
        sw = st.get("status_words") or st.get("status_text") or ""
        av = 1.0
        if num(hp, "food") < 25 or num(hp, "water") < 25:
            av = 0.7
        if any(w in sw for w in ("战斗", "昏迷", "不能动", "重伤")):
            av = 0.45
        world["chat_availability"] = av
    except Exception:
        world["chat_availability"] = 1.0
    try:
        from aqi.body import containers
        world["water_left"] = containers.describe() if containers.best()[1] else ""
    except Exception:
        world["water_left"] = ""
    try:
        from aqi.mind import selfstate
        selfstate.tick(world, st)
        world["self_brief"] = selfstate.brief()
    except Exception:
        world["self_brief"] = ""
    try:
        from aqi.mind import inner
        world["inner_thoughts"] = inner.recent(3)
    except Exception:
        world["inner_thoughts"] = []
    try:
        from aqi.mind import navigation, intentions
        world["nav"] = navigation.advise(st, world)
        world["nav_text"] = navigation.describe(world["nav"])
        adv = world["nav"]
        if adv and (adv.get("options") or []):
            o = adv["options"][0]
            goal = {"sleep": "去睡一觉", "water": "去补水", "food": "去找吃的", "shop": "去镇上找活"}[adv["need"]]
            goal = goal + "（" + o["room"] + "）"
            existed = any(goal == i.get("goal") for i in intentions.all() if i.get("status") == "active")
            if not existed:
                intentions.add(goal, why=world["nav_text"], next_step=o.get("first", ""))
    except Exception:
        world["nav"] = None
        world["nav_text"] = ""
    try:
        from aqi.mind import mapview
        world["mental_map"] = mapview.brief(st) if world.get("nav") else ""
    except Exception:
        world["mental_map"] = ""
    try:
        from aqi.mind import frontier
        world["agenda"] = frontier.agenda()
    except Exception:
        world["agenda"] = {}
    try:
        from aqi.memory import recipes
        world["recipe_index"] = recipes.index(6)
        q = " ".join([st.get("location") or ""] + [a.get("aim", "") for a in (world.get("aims") or [])])
        world["recipe_steps"] = recipes.steps_for(q, 2, st, world)
        m = recipes.match_steps(q, 1, st, world)
        world["recipe_match"] = m[0] if m else []
    except Exception:
        world["recipe_index"] = ""
        world["recipe_steps"] = []
    try:
        from aqi.mind import automations
        automations.push(world, automations.check(st, world))
    except Exception:
        pass
    try:
        from aqi.memory import index
        world["memory_index"] = index.block(8)
    except Exception:
        world["memory_index"] = ""
    try:
        from aqi.mind import autonomy
        world["opportunities"] = autonomy.opportunities(st, world)
    except Exception:
        world["opportunities"] = []

def quest(st, world, read_jq):
    hint = world.get("jq_hint") or ""
    age = time.time() - float(world.get("jq_ts") or 0)
    if age <= 600 and hint:
        try:
            from aqi.memory import knowledge
            knowledge.add("当前任务", hint, "jq")
        except Exception:
            pass
        return hint
    hint = read_jq()
    if hint:
        world["jq_hint"] = hint
        world["jq_ts"] = time.time()
    try:
        from aqi.mind import quest as _quest, understand, questflow, jqexp
        prev = world.get("quest") or {}
        q = None
        try:
            u = understand.parse("jq", hint, st, world)
            if u and (u.get("has_task") is not None):
                q = {"has_task": bool(u.get("has_task")), "finished": bool(u.get("finished")),
                     "name": u.get("target") or "", "kind": "", "remaining": "",
                     "raw": hint, "action": u.get("action") or "",
                     "topics": _quest.ask_topics(hint), "goal": u.get("goal") or "",
                     "tags": u.get("tags") or [], "lines": [hint]}
        except Exception:
            q = None
        if not q:
            q = _quest.parse(hint)
        if prev.get("action") and q.get("action") and not questflow.same(prev.get("action"), q.get("action")):
            questflow.clear(world)
        if _quest.completed(prev, q):
            from aqi.mind import affect
            questflow.clear(world)
            jqexp.on_done()
            world["quest_done"] = int(world.get("quest_done") or 0) + 1
            world.setdefault("notices", []).append(f"任务做完了：{q.get('name')}，可以回去复命")
            try:
                affect.feel("play", 0.08, "任务做完了")
                affect.feel("seeking", 0.05, "任务做完了")
            except Exception:
                pass
            try:
                from aqi.memory import memories
                memories.remember(f"完成了一次任务：{q.get('name')}", 0.75)
            except Exception:
                pass
            import bus
            bus.push("mud", "quest_done", q.get("name", ""), type="task", salience=0.8)
        world["quest"] = q
        act = str(q.get("action") or "")
        if act.lower().startswith("ask ") and " about " in act:
            tgt = act[4:].split(" about ", 1)[0].strip()
            if tgt not in (st.get("npcs") or []) and not (world.get("npc_places") or {}).get(tgt):
                from aqi.mind import info
                info.want("npc:" + tgt, "找到" + tgt, tgt + "在哪")
    except Exception:
        pass
    if hint:
        try:
            from aqi.memory import knowledge
            knowledge.add("当前任务", hint, "jq")
        except Exception:
            pass
    return hint

def social(world):
    try:
        from aqi.mind import objectives
        import bus
        hint = world.get("jq_hint") or ""
        pending = ([{"id": 0, "text": hint, "status": "todo"}] if hint else []) + objectives.pending()
        world["objectives_pending"] = bool(pending)
        heard = " / ".join((m.get("text") or "")[:40] for m in bus.unread_qq(900)[-3:])
        world["heard_qq"] = [m.get("text", "")[:60] for m in bus.unread_qq(1800)[-2:]]
        return pending, heard
    except Exception:
        return [], ""
