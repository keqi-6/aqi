from aqi.memory import knowledge
import re, time
from aqi.core.num import num

def _ask(n, want, why, need):
    try:
        from aqi.social import npc_ask as N
    except Exception:
        return None
    ts = N.topics(str(n))
    if ts:
        topic = want if any(want in t for t in ts) else ts[0]
    else:
        if want in N.tried(str(n)): return None
        topic = want
    return {"kind": "ask", "cmd": f"ask {n} about {topic}", "why": why, "need": need}

def stage_retrieve(ctx, state, world):
    cands = []
    loc = state.get("location") or ""
    for d in (state.get("exits") or []):
        cands.append({"kind": "move", "cmd": d, "why": "出口", "need": "explore"})
    for it in (state.get("room_items") or state.get("items") or [])[:6]:
        cands.append({"kind": "get", "cmd": f"get {it}", "why": "地上有", "need": "food"})
    CONTAINERS = ("hulu", "jiudai", "dai", "wan", "ping", "hu")
    FOODS = ("guo", "jitui", "rou", "bao", "mian", "fan", "dan", "bing", "cai", "tang", "yu", "guozi", "dianxin")
    for it in (state.get("inventory") or [])[:10]:
        low = str(it).lower()
        if any(c in low for c in CONTAINERS):
            try:
                from aqi.body import containers as _ct0
                if str((_ct0.peek(it) or {}).get("level") or "") in ("", "空", "?"):
                    continue
            except Exception:
                pass
            cands.append({"kind": "use", "cmd": f"drink {it}", "why": "容器", "need": "water"})
        elif any(f in low for f in FOODS):
            cands.append({"kind": "use", "cmd": f"eat {it}", "why": "看着能吃", "need": "food"})
    _inv0 = [str(x).lower() for x in (state.get("inventory") or [])]
    _has_food = any(any(f in x for f in FOODS) for x in _inv0)
    if (world.get("drives", {}).get("饥饿") or 0) > 0.2 and not _has_food:
        try:
            from aqi.mind import navigation as _nav4
            _fi = _nav4.find_item("Ye guo", loc)
            if _fi and not _fi.get("here"):
                cands.append({"kind": "move", "cmd": _fi["first"], "why": f"去{_fi['room']}摘野果（记忆里那有）", "need": "food", "goal": "找吃的", "plan_steps": _fi.get("steps") or []})
            elif _fi and _fi.get("here"):
                pass
            else:
                from aqi.mind import info as _info_f
                _kf = _info_f.known_food()
                if _kf and _kf != loc:
                    from aqi.mind import route as _rtf
                    _sf = _rtf.steps(loc, _kf)
                    if _sf:
                        cands.append({"kind": "move", "cmd": _sf[0][0], "why": f"去记得有吃的：{_kf}",
                                      "need": "food", "goal": "找吃的",
                                      "plan_steps": [x[0] if isinstance(x, (list, tuple)) else x for x in _sf]})
                else:
                    _info_f.want("food_location", "找到吃的", "哪里有吃的")
                    for _cf in _info_f.choose("food_location", state, world, npcs, topics=("吃的", "食物", "野果"), need="food", why_ask="哪有吃的"):
                        cands.append(_cf)
        except Exception:
            pass
    _shop_now = world.get("shop") or []
    _shop_mem = world.get("shop_memory") or []
    try:
        from aqi.mind import belief as _b
        if _shop_mem and _b.stale("shop", loc, 24):
            _shop_mem = []
            cands.append({"kind": "info", "cmd": "list", "why": "记忆里的货过期了，重新看看", "need": "info"})
    except Exception:
        pass
    if not _shop_now and any(w in loc for w in ("铺", "店", "行")) and not _shop_mem:
        cands.append({"kind": "info", "cmd": "list", "why": "进店了，先看看卖什么", "need": "info"})
    elif not _shop_now and _shop_mem:
        cands.append({"kind": "info", "cmd": "list", "why": "记忆里有货，先看看价变了没", "need": "info"})
    for s in _shop_now[:6]:
        cands.append({"kind": "buy", "cmd": f"buy {s['id']}", "why": f"货架：{s.get('price','')}", "need": "food"})
    if any(w in loc for w in ("铺", "店", "行")) and (world.get("drives", {}).get("想挣钱") or 0) > 0.3:
        _keep = ("hulu", "guo", "jitui", "rou", "bao", "mian", "fan", "dan", "shui", "jiu")
        _sell = [str(x) for x in (state.get("inventory") or []) if not any(k in str(x).lower() for k in _keep)]
        for _it in _sell[:2]:
            cands.append({"kind": "sell", "cmd": f"sell {_it}", "why": f"缺钱，把{_it}卖了", "need": "money"})
    hp = state.get("hp_num") or {}
    npcs = state.get("npcs") or []
    if num(hp, "water") < 150:
        from aqi.mind import info as _info_w
        from aqi.world import places as _pl
        # 地点经验在记忆层：把所有有证据的补水点都作为候选，不预选唯一答案
        _rooms = [r for r in (_pl.known("water", last=False) or []) if r != loc]
        if not _rooms:
            _info_w.want("water_location", "找到水源", "哪里有水/井/河")
            for _c in _info_w.choose("water_location", state, world, npcs,
                                     topics=("水", "水源", "井", "河"), need="water", why_ask="哪有水"):
                cands.append(_c)
        else:
            try:
                from aqi.mind import route as _rt_w
                _pairs = []
                for _r in _rooms:
                    _seq = _rt_w.steps(loc, _r)
                    if _seq:
                        _m = _pl.info("water", _r) or {}
                        _pairs.append((_r, _seq, _m))
                # 免费优先、近优先；不预选单一答案
                _pairs.sort(key=lambda x: (bool(x[2].get("needs_money")), len(x[1])))
                for _r, _seq, _m in _pairs[:3]:
                    _how = str(_m.get("how") or "")
                    _tag = {"fill": "能装水", "buy_drink": "买喝的", "drink": "能喝"}.get(_how, "")
                    _why = f"去{_r}" + (f"（{_tag}）" if _tag else "")
                    cands.append({"kind": "move", "cmd": _seq[0][0], "why": _why,
                                  "need": "water", "goal": "补水",
                                  "plan_steps": [x[0] if isinstance(x, (list, tuple)) else x for x in _seq]})
            except Exception:
                pass
    if num(hp, "water") < 60 and npcs:
        for n in npcs[:2]:
            _c = _ask(n, "水", "渴死了，问人", "water")
            if _c: cands.append(_c)
    if num(hp, "food") < 60 and npcs:
        for n in npcs[:2]:
            _c = _ask(n, "吃的", "饿，问人", "food")
            if _c: cands.append(_c)
    for m in (world.get("means") or [])[:3]:
        cands.append({"kind": "mean", "cmd": "", "why": m.get("how", ""), "where": m.get("where", ""), "need": "goal"})
    # 储备：渴不渴都把空容器装满（这地方可能有水源）
    for it in (state.get("inventory") or [])[:6]:
        low = str(it).lower()
        if any(c in low for c in CONTAINERS):
            try:
                from aqi.mind import info as _iw1
                _known_w2 = _iw1.known_water()
            except Exception:
                _known_w2 = ""
            if world.get("water_here") == loc or _known_w2 == loc:
                cands.append({"kind": "stock", "cmd": f"fill {it}", "why": "先灌满带走", "need": "stock"})
            break
    drv = world.get("drives") or {}
    if (drv.get("困") or 0) > 0.85 or (drv.get("疲惫") or 0) > 0.8:
        from aqi.mind import info as _info
        if world.get("sleep_here") == (state.get("location") or "") or _info.bed_here(state):
            cands.append({"kind": "sleep", "cmd": "sleep", "why": "困了，这有床", "need": "sleep"})
        elif not _info.known_bed():
            for _c in _info.choose("bed_location", state, world, npcs, topics=("睡觉", "客栈", "床"),
                                   need="sleep", why_ask="哪有床"):
                cands.append(_c)
    # 知识里若提到"这个房间 + 某个动作"，把它变成候选（她自己的经验优先）
    try:
        loc = state.get("location") or ""
        for h in knowledge.search(loc, k=3):
            for cmd in re.findall(r"\b(climb up|climb down|fill \w+|get \w+|sleep|swim|enter|out)\b", h["text"], re.I):
                if cmd.lower() == "sleep":
                    from aqi.mind import info as _info_k
                    if world.get("sleep_here") != (state.get("location") or "") and not _info_k.bed_here(state): continue
                cands.append({"kind": "know", "cmd": cmd.lower(), "why": "记得这儿能这么走", "need": "goal"})
    except Exception:
        pass
    if not any((c.get("kind") == "ask") for c in cands):
        cands.append({"kind": "quest", "cmd": "jq", "why": "看看有没有活接", "need": "quest"})
    if world.get("broke"):
        for it in (state.get("inventory") or [])[:5]:
            low = str(it).lower()
            if not any(c in low for c in CONTAINERS + FOODS):
                cands.append({"kind": "sell", "cmd": f"sell {it}", "why": "换点钱", "need": "money"})
    try:
        from aqi.memory import skills as _sk
        _q = " ".join([state.get("location") or ""] + [a.get("id", "") for a in (world.get("aims") or [])])
        for _c in _sk.retrieve(_q, k=2):
            cands.append({"kind": "skill", "cmd": _c, "why": "以前这么做成过", "need": "goal"})
    except Exception:
        pass
    try:
        from aqi.mind import tasks as _tasks
        _desc, _step = _tasks.peek()
        if _desc and _step:
            cands.append({"cmd": _step, "why": f"继续任务：{_desc}", "need": "intention"})
    except Exception:
        pass
    try:
        from aqi.mind import readiness as _rd
        _r = _rd.state(state)
        world["readiness"] = _r
        _loc = state.get("location") or ""
        _cool = time.time() - float(world.get("supply_cooldown") or 0) < 600
        try:
            from aqi.mind import info as _iw0
            _known_w = _iw0.known_water()
        except Exception:
            _known_w = ""
        _at_supply = ((world.get("water_here") == _loc) or (world.get("food_here") == _loc)
                      or _known_w == _loc) and not _cool
        if not _r["ready"]:
            cands.append({"kind": "ready", "cmd": "hp", "why": "整备：" + _rd.summary(state), "need": "ready"})
            if _at_supply:
                cands.append({"kind": "ready", "cmd": "drink hulu", "why": "这里能补，喝到不能再喝", "need": "ready"})
                cands.append({"kind": "ready", "cmd": "fill hulu", "why": "灌满再走", "need": "ready"})
                cands.append({"kind": "ready", "cmd": "eat ye guo", "why": "吃到饱再走", "need": "ready"})
    except Exception:
        pass
    # 没头绪时，看一眼 jq（她从经验里学到这有用）
    try:
        from aqi.mind import jqexp as _jq
        from aqi.mind import intentions as _I
        _stalled = _I.stalled()
        _stay = int(world.get("stay_count") or 0)
        if (not (world.get("quest") or {}).get("has_task") and not world.get("nav")) or _stalled or _stay >= 8:
            _why = "没头绪，看看 jq" if not _stalled else ("原打算一直没进展（" + _stalled[0]["goal"][:12] + "），看看 jq")
            if _stay >= 8: _why = "在这待太久了，看看 jq 有没有别的线索"
            cands.append({"kind": "jq", "cmd": "jq", "why": _why + "（" + (_jq.note() or "通常有线索") + "）", "need": "quest"})
        if _stay >= 8:
            for _d in (world.get("frontier") or [])[:2]:
                cands.append({"kind": "move", "cmd": _d, "why": "换个方向，别在这一直打转", "need": "curious"})
    except Exception:
        pass
    # jq 给出的动作：直接作为候选
    try:
        _q = world.get("quest") or {}
        _act = str(_q.get("action") or "")
        from aqi.mind import questflow as _qf
        if _qf.pending(world):
            cands.append({"kind": "quest", "cmd": "jq", "why": "这一步做完了，看看下一步/复命", "need": "quest"})
            _act = ""
        from aqi.mind import navigation as _nvn
        if _q.get("has_task") and _act and not _act.lower().startswith("ask "):
            if _act.lower().startswith("follow "):
                _tgt2 = _act[7:].strip()
            else:
                _tgt2 = _act.split()[1] if len(_act.split()) > 1 else ""
            _real2 = next((x for x in (state.get("npcs") or []) if _nvn.norm_name(x) == _nvn.norm_name(_tgt2)), None) if _tgt2 else None
            if _tgt2 and not _real2:
                from aqi.mind import navigation as _nav5
                _f2 = _nav5.find_npc(_tgt2, state.get("location") or "")
                if not _f2:
                    try:
                        from aqi.mind import route as _rt2
                        _seq2 = _rt2.steps(state.get("location") or "", _tgt2)
                        if _seq2:
                            _f2 = {"room": _tgt2, "first": _seq2[0][0],
                                   "steps": [(x[0] if isinstance(x, (list, tuple)) else x) for x in _seq2]}
                    except Exception:
                        pass
                if _f2 and _f2.get("first"):
                    cands.append({"kind": "move", "cmd": _f2["first"], "why": f"去{_f2['room']}做：{_act}",
                                  "need": "quest", "goal": "任务动作", "plan_steps": _f2.get("steps") or []})
                    _act = ""
                elif _act.lower().startswith("go ") and _tgt2 and state.get("location") != _tgt2:
                    # 目标地点不在已知地图里：先补信息（问人/本地地图），不硬走
                    try:
                        from aqi.mind import info as _info_go
                        _key_go = "room:" + _tgt2
                        _info_go.want(_key_go, "找到" + _tgt2, _tgt2 + "在哪")
                        cands += _info_go.choose(_key_go, state, world, state.get("npcs") or [],
                                                 topics=(_tgt2, "路", "怎么走"), need="quest",
                                                 why_ask="怎么走")
                    except Exception:
                        pass
                    cands.append({"kind": "info", "cmd": "localmaps", "why": "看看本地地图，找" + _tgt2,
                                  "need": "quest"})
                    _act = ""
                elif _act.lower().startswith("go ") and state.get("location") == _tgt2:
                    world["jq_ts"] = 0  # 已到达，下一轮必须刷新任务
                    cands.append({"kind": "quest", "cmd": "jq", "why": "已经到了，看看下一步", "need": "quest"})
                    _act = ""
        _tags0 = _q.get("tags") or []
        if _q.get("has_task") and not _act and _tags0:
            try:
                from aqi.mind import affordance as _afd0
                for _ac0 in _afd0.matching(_tags0, state.get("location") or ""):
                    cands.append({"kind": "quest", "cmd": _ac0, "why": "这里能做：" + _ac0, "need": "quest"})
                if "dress" in _tags0 and not world.get("dressed"):
                    cands.append({"kind": "quest", "cmd": "wear all", "why": "需要穿上衣服", "need": "quest"})
            except Exception:
                pass
        if _q.get("has_task") and _act:
            _ok = True
            if _act.lower().startswith("follow ") and _tgt2:
                _real3 = next((x for x in (state.get("npcs") or []) if _nvn.norm_name(x) == _nvn.norm_name(_tgt2)), None)
                if _real3:
                    _act = "follow " + _real3
            if _act.lower().startswith("ask ") and " about " in _act:
                _npc = _act[4:].split(" about ", 1)[0].strip()
                from aqi.mind import navigation as _nvn
                _real = next((x for x in (state.get("npcs") or []) if _nvn.norm_name(x) == _nvn.norm_name(_npc)), None)
                _ok = bool(_real)
                if not _ok:
                    from aqi.mind import navigation as _nav3
                    _pl = (world.get("npc_places") or {}).get(_npc) or ""
                    if _pl:
                        from aqi.mind import route as _rt
                        _seq = _rt.steps(state.get("location") or "", _pl)
                        if _seq:
                            cands.append({"kind": "move", "cmd": _seq[0][0], "why": f"去{_pl}找{_npc}（问到的）",
                                          "need": "quest", "goal": f"找{_npc}",
                                          "plan_steps": [(x[0] if isinstance(x, (list, tuple)) else x) for x in _seq]})
                    _f = _nav3.find_npc(_npc, state.get("location") or "")
                    if not _f:
                        try:
                            from aqi.mind import affordance as _afd2
                            for _ac in _afd2.for_room(state.get("location") or "")[:2]:
                                cands.append({"kind": "interact", "cmd": _ac, "why": f"这里能：{_ac}", "need": "quest",
                                              "goal": f"找{_npc}"})
                        except Exception:
                            pass
                        from aqi.mind import info as _info_q3
                        _info_q3.want("npc:" + _npc, "找到" + _npc, _npc + "在哪")
                        for _qc in _info_q3.choose("npc:" + _npc, state, world, state.get("npcs") or [],
                                                   topics=(_npc, "丫鬟", "客栈", "路"), need="quest",
                                                   why_ask="在哪"):
                            cands.append(_qc)
                    if _f:
                        cands.append({"kind": "move", "cmd": _f["first"], "why": f"去{_f['room']}找{_npc}（上次在那见过）", "need": "quest", "goal": f"找{_npc}", "plan_steps": _f.get("steps") or []})
                    else:
                        for _n in (state.get("npcs") or [])[:1]:
                            _c = _ask(_n, _npc, f"打听{_npc}在哪", "quest")
                            if _c: cands.append(_c)
            if _ok:
                _cmd = _act
                if _act.lower().startswith("ask ") and " about " in _act and _real:
                    _topic2 = _act.split(" about ", 1)[1]
                    _tops = _q.get("topics") or []
                    try:
                        from aqi.social import npc_ask as _na5
                        _tried = set(_na5.tried(str(_real)) or [])
                        _normt = lambda x: re.sub(r"[！!。？?，,\s]+$", "", str(x).strip())
                        _triedn = {_normt(x) for x in _tried}
                        _nextt = next((x for x in _tops if _normt(x) not in _triedn
                                       or getattr(_na5, "retryable", lambda *a: False)(_real, _normt(x))), None)
                        if _nextt: _topic2 = _nextt
                        elif _tops:
                            cands.append({"kind": "quest", "cmd": "jq", "why": "都问完了，看看下一步", "need": "quest"})
                            _act = ""
                    except Exception:
                        pass
                    if _act: _cmd = f"ask {_real} about {_topic2}"
                if _act:
                    cands.append({"kind": "quest", "cmd": _cmd, "why": "按任务提示：" + str(_q.get("raw", ""))[:40], "need": "quest"})
    except Exception:
        pass
    # 正常玩家会做的：看面板、看技能、问路、看地图
    try:
        cands.append({"kind": "info", "cmd": "score", "why": "看看自己的经验、钱和状态", "need": "info"})
        cands.append({"kind": "info", "cmd": "skills", "why": "看看自己会什么", "need": "info"})
        if not (world.get("quest") or {}).get("has_task"):
            cands.append({"kind": "info", "cmd": "localmaps", "why": "看看附近还有什么地方", "need": "info"})
    except Exception:
        pass
    try:
        _nav = world.get("nav") or {}
        for o in (_nav.get("options") or [])[:2]:
            if o.get("first"):
                cands.append({"kind": "move", "cmd": o["first"], "why": f"去{o['room']}：{o['route']}", "need": "nav", "goal": "去目的地", "plan_steps": o.get("steps") or []})
    except Exception:
        pass
    try:
        from aqi.mind import explore as _ex
        if _ex.stuck(state, world):
            for d in (world.get("frontier") or [])[:3]:
                cands.append({"kind": "move", "cmd": d, "why": "这方向没走过，去看看", "need": "curious"})
            if world.get("nav") and world["nav"].get("unknown"):
                for n in (state.get("npcs") or [])[:1]:
                    _c = _ask(n, "客栈", "问问哪里有床/客栈", "sleep")
                    if _c: cands.append(_c)
        if _ex.stuck(state, world) and not world.get("frontier"):
            t = world.get("try_cmd")
            if t: cands.append({"kind": "try", "cmd": f"help {t}", "why": f"试试没做过的事：{t}", "need": "curious"})
            for n in (state.get("npcs") or [])[:1]:
                _c = _ask(n, "路", "问问附近还有什么去处", "curious")
                if _c: cands.append(_c)
    except Exception:
        pass
    try:
        from aqi.mind import frontier as _fr
        import json as _json, os as _os
        _m = _json.load(open(_os.path.join(_os.environ.get("AQI_MUD", "/opt/qqbot/mud"), "map.json")))
        world["frontier"] = _fr.frontier(state, _m)
    except Exception:
        world["frontier"] = []
    try:
        from aqi.mind import habits as _hb
        _stk = _hb.stock(state)
        world["stock"] = _stk
        if _hb.check_due(world):
            cands.append({"kind": "habit", "cmd": "hp", "why": "游侠习惯：先看看自己什么状态", "need": "care"})
            cands.append({"kind": "habit", "cmd": "i", "why": "游侠习惯：清点身上的家当", "need": "care"})
        if _stk.get("food_items", 0) < 2 and any("Ye guo" in str(x) for x in ((state.get("room_items") or state.get("items") or []))):
            cands.append({"kind": "habit", "cmd": "get ye guo", "why": "干粮不够，看到就多摘两颗", "need": "stock"})
        if _stk.get("containers", 1) < 2:
            cands.append({"kind": "habit", "cmd": "get hulu", "why": "多备一个容器，路上才够喝", "need": "stock"})
    except Exception:
        pass
    _hp = (state.get("hp_num") or {})
    if num(_hp, "water") < 250:
        try:
            from aqi.body import containers as _ct
            _n, _name, _lvl = _ct.best()
        except Exception:
            _n, _name = 0, ""
        if _n > 0:
            cands.append({"kind": "use", "cmd": f"drink {_name}", "why": f"葫芦里还有 {_n} 口，先喝这个", "need": "water"})
        else:
            if (state.get("inventory") or []) and any("Hulu" in str(x) for x in (state.get("inventory") or [])):
                cands.append({"cmd": "look hulu", "why": "先看看壶里还剩多少", "need": "water"})
            else:
                cands.append({"cmd": "fill hulu", "why": "灌满再走", "need": "water"})
    if num(_hp, "food") < 200 and any("Ye guo" in str(x) for x in (state.get("room_items") or state.get("items") or [])):
        cands.append({"cmd": "get ye guo", "why": "多摘几颗带着，别只吃一口", "need": "food"})
    if not (world.get("quest") or {}).get("has_task"):
        cands.append({"cmd": "jq", "why": "还没接任务，先看看有什么活", "need": "money"})
    try:
        from aqi.mind import learn_cmd as _lc
        _hp7 = state.get("hp_num") or {}
        if (num(_hp7, "water") > 100 and num(_hp7, "food") > 100
                and not (world.get("quest") or {}).get("has_task")):
            _t = _lc.next_topic()
            if _t: cands.append({"kind": "help", "cmd": f"help {_t}", "why": f"学一下 {_t} 是干什么的", "need": "grow"})
    except Exception:
        pass
    try:
        from aqi.mind import learn_cmd as _lc3
        _hp8 = state.get("hp_num") or {}
        _r = _lc3.restorative()
        if _r and (_hp8.get("water") or 0) > 200 and (_hp8.get("food") or 0) > 200:
            cands.append({"kind": "grow", "cmd": _r, "why": "学过：这能恢复", "need": "grow"})
    except Exception:
        pass
    try:
        from aqi.mind import progress as _pg
        for _c in _pg.opportunities(state, world):
            cands.append(_c)
    except Exception:
        pass
    try:
        from aqi.mind import intentions as _I5, behavior as _bh5
        _it5 = _I5.current()
        if _it5:
            _ch5 = _bh5.lookup(_it5.get("goal", ""), state, world)
            if _ch5:
                cands.append({"kind": "recipe", "cmd": _ch5[0], "why": "记得怎么做：" + _it5["goal"][:16],
                              "need": "goal", "goal": _it5["goal"], "plan_steps": _ch5})
    except Exception:
        pass
    t = world.get("try_cmd")
    if t: cands.append({"kind": "learn", "cmd": f"help {t}", "why": "没试过的命令", "need": "curiosity"})
    _prio = {"quest": 5, "safety": 5, "water": 4, "food": 4, "sleep": 4, "money": 3}
    _idx, _uniq = {}, []
    for _c in cands:
        _k = str(_c.get("cmd") or "").lower()
        if not _k: continue
        if _k in _idx:
            _old = _uniq[_idx[_k]]
            if _prio.get(_c.get("need"), 1) > _prio.get(_old.get("need"), 1):
                _uniq[_idx[_k]] = _c
            continue
        _idx[_k] = len(_uniq); _uniq.append(_c)
    world["candidates_raw"] = _uniq
    return len(cands)
