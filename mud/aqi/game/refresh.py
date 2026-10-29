"""决策前刷新：环境/身体上下文、任务、QQ 听来。只读感知并写 world。"""
import time
from aqi.core.num import num

def _route_for_need(st, world):
    """目标必须来自已知地点/地图 guidance；不知道就空，不猜。"""
    try:
        aims = world.get("aims") or []
        kind = (aims[0] or {}).get("id", "") if aims else ""
        if kind not in ("water", "food", "sleep", "shop"):
            return ""
        loc = st.get("location") or ""
        from aqi.world import places
        target = places.known(kind)
        if not target:
            from aqi.mind import navigation
            opts = navigation.places(kind, loc)
            target = (opts[0] or {}).get("room") if opts else ""
        if not target:
            return ""
        from aqi.mind import route
        return route.describe_steps(loc, target)
    except Exception:
        return ""


def context(st, world):
    try:
        from aqi.mind import needs, habits
        world["needs"] = needs.assess(world, st)
        world["stock"] = habits.stock(st)
    except Exception:
        world["needs"] = {}
        world["stock"] = {}
    try:
        sc = st.get("score") or {}
        _cash = st.get("wealth") or st.get("money") or ""
        _dep = sc.get("deposit") or sc.get("存款") or ""
        _parts = []
        if _cash:
            _parts.append("现金 " + str(_cash))
        if _dep:
            _parts.append("存款 " + str(_dep))
        world["money"] = "；".join(_parts) or world.get("money") or ""
        world["shop"] = st.get("shop") or world.get("shop") or []
        world["weather"] = st.get("weather") or world.get("weather") or ""
    except Exception:
        world["money"] = world.get("money") or ""
        world["shop"] = world.get("shop") or []
        world["weather"] = world.get("weather") or ""
    try:
        world["route"] = _route_for_need(st, world)
    except Exception:
        world["route"] = ""
    try:
        world["route_steps"] = []
        npcs = st.get("npcs") or []
        if npcs:
            seen = world.setdefault("npc_seen", {})
            now = time.time()
            for n in npcs:
                seen[str(n).lower()] = {"room": st.get("location") or "", "ts": now,
                                        "source": "observed"}
        q = world.get("quest") or {}
        act = str(q.get("action") or "")
        if act.lower().startswith("ask ") and " about " in act:
            tgt = act[4:].split(" about ", 1)[0].strip()
            from aqi.mind import navigation
            found = navigation.find_npc(tgt, st.get("location") or "", world=world, fresh_only=True)
            if found:
                world["route"] = found.get("route") or world.get("route")
                world["route_steps"] = found.get("steps") or []
                world["route_target"] = found.get("room") or ""
    except Exception:
        world["route_steps"] = []
    try:
        from aqi.mind import place_sense
        world["place_sense"] = place_sense.sense(
            world, st, st.get("raw") or st.get("screen") or "")
    except Exception:
        world["place_sense"] = None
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
        world["water_left"] = containers.describe()
    except Exception:
        world["water_left"] = ""
    try:
        from aqi.mind import selfstate
        from aqi.social import qq_mind
        selfstate.tick(world, st, group=qq_mind.latest_group())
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
        _nav0 = world["nav"] or {}
        if _nav0.get("need") == "water" and any(o.get("here") for o in (_nav0.get("options") or [])):
            world["water_here"] = st.get("location") or ""
        # 不自动生成 intention：nav 只做候选，由她自己在决策里选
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
    try:
        nav = world.get("nav") or {}
        opts = nav.get("options") or []
        if opts:
            o = opts[0]
            cand = {"kind": "nav", "text": nav.get("text") or world.get("nav_text") or "身体需要",
                    "cmd": o.get("first") or "", "why": world.get("nav_text") or "",
                    "need": nav.get("need") or ""}
            lst = world.setdefault("opportunities", [])
            if cand.get("cmd") and not any(x.get("kind") == "nav" for x in lst):
                lst.insert(0, cand)
    except Exception:
        pass

def quest_route(loc, q):
    """把 quest 的 go <target> 变成候选路线；不建 plan，不强制。"""
    act = str((q or {}).get("action") or "").strip()
    if not act.lower().startswith("go ") or not loc:
        return {}
    target = act[3:].strip()
    if not target:
        return {}
    try:
        from aqi.mind import route
        _raw = route.steps(loc, target)
        steps = [d for d, _room in _raw if d]
    except Exception:
        steps = []
    return {"target": target, "steps": steps} if steps else {}


def quest(st, world, read_jq):
    hint = world.get("jq_hint") or ""
    age = time.time() - float(world.get("jq_ts") or 0)
    # 缓存只省“重新发 jq”，不省“解析 quest”：hint 变了必须更新任务
    if age > 600 or not hint:
        hint = read_jq()
        if hint:
            world["jq_hint"] = hint
            world["jq_ts"] = time.time()
            try:
                from aqi.mind import jqexp as _jq
                _jq.on_jq(True)
            except Exception:
                pass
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
        try:
            _qr = quest_route(st.get("location") or "", q)
            world["quest_route"] = _qr
            if _qr.get("steps") and not world.get("plan") and not world.get("route_steps"):
                # 只是候选路线；LLM 自己选第一步后 turn.take 才建 plan
                world["route_steps"] = _qr["steps"]
                world["route_target"] = _qr["target"]
                world["route"] = "quest:" + _qr["target"]
        except Exception:
            world["quest_route"] = {}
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
        hint = world.get("jq_hint") or ""
        pending = ([{"id": 0, "text": hint, "status": "todo"}] if hint else []) + objectives.pending()
        world["objectives_pending"] = bool(pending)
        # 单流+标签：QQ 事件先由注意力选 top-k；闲聊可被知道，但不自动成动作。
        try:
            import bus
            from aqi.mind import attention as _att
            evs = [m for m in bus.recent(3600, "qq") if m.get("kind") == "in"]
            world["heard_qq"] = _att.select_events(evs, current="mud", k=3)
        except Exception:
            world["heard_qq"] = []
        return pending, ""
    except Exception:
        return [], ""
