"""动作后的学习：只把可观测结果写回世界/技能，不做决策。"""
import re
import time

FILL_OK = "装满清水"
FILL_NO_WATER = ("没有地方可以装水", "这地方可没水")
DRINK_EMPTY = ("一滴也不剩", "是空的", "已经空")


def supply_evidence(cmds, allout):
    """按游戏显式文本给 fill/drink 三态：ok / not_water / unknown / none。

    一手：pkuxkx feature/liquid.c:86-100
      - 成功固定 "将...装满清水。"
      - 无水固定 "这里没有地方可以装水。"
      - 其它（busy/没带容器/输出截断）都是 unknown，不得据此改水源。
    """
    text = str(allout or "")
    cmds_l = [str(c).lower() for c in (cmds or [])]
    fill = "none"
    if any(c.startswith("fill") for c in cmds_l):
        if FILL_OK in text:
            fill = "ok"
        elif any(x in text for x in FILL_NO_WATER):
            fill = "not_water"
        else:
            fill = "unknown"
    drink = "none"
    if any(c.startswith("drink") for c in cmds_l):
        drink = "empty" if any(x in text for x in DRINK_EMPTY) else "unknown"
    return {"fill": fill, "drink": drink}


def learn_supply(world, st, before, cmds, allout):
    """从 fill/drink/get 的真实结果学习水源、食物点；unknown 不改事实。"""
    pre, post = st.get("hp_num") or {}, before.get("hp_num") or {}
    pre_inv = [str(x).lower() for x in (st.get("inventory") or [])]
    post_inv = [str(x).lower() for x in (before.get("inventory") or [])]
    ev = supply_evidence(cmds, allout)
    filled = ev["fill"] == "ok"
    got_food = any(str(c).lower().startswith("get") for c in (cmds or [])) and len(post_inv) > len(pre_inv)
    loc = before.get("location") or st.get("location")

    if ev["drink"] == "empty":
        try:
            from aqi.body import containers as _ct0
            _ct0.mark_empty("hulu")
        except Exception:
            pass

    if ev["fill"] == "not_water":
        from aqi.world import places
        places.clear_here(world, "water")
        world["supply_cooldown"] = time.time()
        try:
            places.forget("water", loc)
            places.mark_denied("water", loc, why="fill: 这里没有地方可以装水")
        except Exception:
            pass
        try:
            from aqi.mind import info as _info
            _info.reset("water_location")
        except Exception:
            pass
        world.setdefault("notices", []).append("这里灌不上水，可能不是水源，先换个地方")
    elif filled:
        from aqi.world import places
        places.set_here(world, "water", loc)
        try:
            places.learn("water", loc, source="confirmed", conf=1.0)
            from aqi.mind import info as _info
            _info.learn_place("water_location", "water", loc)
        except Exception:
            pass
    # fill == unknown/none：保持 water_here / place_learned 不变

    if got_food:
        from aqi.world import places
        places.set_here(world, "food", loc)
        try:
            places.learn("food", loc, source="observed")
        except Exception:
            pass
    return {"filled": filled, "got_food": got_food,
            "water_here": world.get("water_here"),
            "fill_evidence": ev["fill"], "drink_evidence": ev["drink"]}

def learn_trade(world, before, after, cmd):
    """只记录可观察的现金前后差；没有变化/不可解析就不写。"""
    try:
        from aqi.body import parse
        b = (before or {}).get("wealth") or ""
        a = (after or {}).get("wealth") or ""
        if not b or not a or b == a:
            return None
        delta = parse.cash_value(a) - parse.cash_value(b)
        t = {"cmd": str(cmd), "from": b, "to": a, "delta": delta}
        world["last_trade"] = t
        world.setdefault("trades", []).append(t)
        world["trades"] = world["trades"][-10:]
        return t
    except Exception:
        return None


MOVE_PENDING = "pending_move"
MOVE_PENDING_TTL = 90.0


def _consume_pending_move(world, loc, now):
    """上一轮没等到落地的特殊移动（climb 有 busy 延迟），这一轮观测到换房才落边。

    一手：pkuxkx d/newbie_lxsz/huanpo.c:35-75 —— climb down|path 后 start_busy(6)，
    call_out(climb_finish,8) 才 move 到未明谷；本回合 look 仍在原房间，
    旧逻辑永远记不上这条边。
    """
    pend = (world or {}).get(MOVE_PENDING) or {}
    if not pend:
        return
    try:
        fresh = now - float(pend.get("ts") or 0) <= MOVE_PENDING_TTL
    except Exception:
        fresh = False
    if not fresh:
        world.pop(MOVE_PENDING, None)
        return
    frm = str(pend.get("from") or "")
    cmd = str(pend.get("cmd") or "")
    if loc and frm and loc != frm and cmd:
        from aqi.mind import worldmap
        m = worldmap.load()
        worldmap.record_move(m, frm, cmd, loc, True)
        worldmap.save(m)
        world.pop(MOVE_PENDING, None)


def learn_move(world, st, before, cmds):
    """从一次真实移动学习房间/方向/地图边。"""
    from aqi.body import canon
    from aqi.mind import worldmap
    now = time.time()
    loc = before.get("location") or before.get("room") or ""
    _consume_pending_move(world, loc, now)
    if loc and loc != "未知":
        try:
            if loc not in worldmap.load().get("rooms", {}):
                world["last_new_room_ts"] = time.time()
        except Exception:
            pass
    prev = st.get("location") or ""
    dirs = []
    for x in (cmds or []):
        x = canon.canon(str(x))
        if x in canon.DIR_ALIAS:
            dirs.append(x)
        elif x.startswith("climb"):
            # climb path 是特殊命令；不猜 up/down，按实际命令记边
            dirs.append(x)
    if prev and loc and prev != loc and len(dirs) == 1:
        m = worldmap.load()
        worldmap.record_move(m, prev, dirs[0], loc, True)
        worldmap.save(m)
    elif len(dirs) == 1 and str(dirs[0]).startswith("climb"):
        # 延迟动作：本回合还看不到新房间，先记下起点/命令，下一轮消费
        world[MOVE_PENDING] = {"from": loc or prev, "cmd": dirs[0], "ts": now}
    world["last_dir"] = dirs[0] if dirs else ""
    return {"from": prev, "to": loc, "dir": world["last_dir"]}

def learn_appraisal(world, results, turn_ok, progress_ok):
    """动作结果→情绪：只按 outcome，不按具体命令/词表。"""
    try:
        from aqi.social import affect
        if progress_ok:
            affect.feel("play", 0.03, "做到了一点")
            affect.feel("seeking", 0.02, "还有得做")
        if not turn_ok:
            affect.feel("panic", 0.02, "没完全做成")
            if not progress_ok:
                affect.feel("fear", 0.01, "卡住了")
        world["appraisal"] = {"turn_ok": bool(turn_ok), "progress_ok": bool(progress_ok),
                              "n": len(results or [])}
        return world["appraisal"]
    except Exception:
        return None


def _verb(c):
    return str(c or "").split()[0].lower() if str(c or "").strip() else ""

def learn_action_effects(world, st, before, ok, cmds, allout, progress_ok=None):
    """成功/失败带来的行为、教训、意图进展、饱足、饮水收益。

    ok 是整轮是否全成功；progress_ok 是至少一条动作有效。eat 成功
    不能被同轮 drink 失败吃掉，但整轮计划仍算未完成。
    """
    progress_ok = ok if progress_ok is None else bool(progress_ok)
    try:
        if ok and not world.get("plan") and len(cmds or []) >= 2:
            from aqi.mind import behavior as _bh, intentions as _I
            _it = _I.current()
            _goal = (_it or {}).get("goal") or ((world.get("quest") or {}).get("name")
                                                or ("在" + (before.get("location") or "")))
            _bh.record(_goal, cmds, state=st, world=world)
    except Exception:
        pass
    try:
        if not ok and cmds:
            from aqi.memory import lessons as _ls
            _ls.record(cmds[0], allout, before.get("location") or "")
            from aqi.mind import intentions as _I
            _it = _I.current()
            if _it and _it.get("next") and _verb(cmds[0]) == _verb(_it["next"]):
                _kind = "info" if re.search(r"不知道|没听说|打听|问", allout or "") else "ability"
                _I.fail(_it["id"], (allout or "")[:60], _kind)
    except Exception:
        pass
    try:
        _eats = sum(1 for c in (cmds or []) if c.lower().startswith("eat "))
        if _eats and progress_ok:
            from aqi.mind import outcome as _oc
            _oc.learn_food(st.get("hp_num"), before.get("hp_num"), _eats)
    except Exception:
        pass
    try:
        from aqi.mind import intentions as _I, outcome as _oc
        _it = _I.current()
        if _it:
            _pr = 0.0
            for _c in (cmds or []):
                _pr = max(_pr, _oc.progress_toward(_c, st, world, _it))
            _newp = min(1.0, float(_it.get("progress", 0)) + _pr * 0.25)
            _nxt = _it.get("next")
            if _nxt and any(_verb(_c) == _verb(_nxt) for _c in (cmds or [])):
                _nxt = None
            _I.touch(_it["id"], progress=_newp, next_step=_nxt,
                     note=("做了 " + " → ".join(cmds or []))[:40])
            if _newp >= 0.9:
                _I.complete(_it["id"], "做成了")
    except Exception:
        pass
    try:
        if progress_ok:
            from aqi.mind import needs as _nd
            for _c in (cmds or []):
                _l = _c.lower()
                if _l.startswith("drink") or _l.startswith("fill"):
                    _nd.satisfy("water", 0.4)
                elif _l.startswith("eat"):
                    _nd.satisfy("food", 0.5)
                elif _l.startswith("sleep"):
                    _nd.satisfy("sleep", 0.8)
    except Exception:
        pass
    try:
        _drinks = sum(1 for c in (cmds or []) if c.lower().startswith(("drink ", "he ")))
        if _drinks and progress_ok:
            from aqi.body import containers as _ct
            _g = _ct.learn_sip_gain(st.get("hp_num"), before.get("hp_num"), _drinks)
            if _g:
                world["sip_gain"] = _g
    except Exception:
        pass
    try:
        # 逐命令效果由 _record 的 turn_results 学习；这里只在没有逐命令结果时兜底
        if len(cmds or []) == 1 and not world.get("last_command_results"):
            from aqi.mind import effects
            effects.observe(cmds[0], st, before)
    except Exception:
        pass
    try:
        from aqi.mind import explore as _ex
        _ex.visit(before.get("location") or before.get("room") or "")
    except Exception:
        pass
