"""动作后的学习：只把可观测结果写回世界/技能，不做决策。"""
import re
import time
from aqi.memory import facade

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


def _cmd_loc(results, cmds, cmd_name, fallback=""):
    """R1：找 cmd_name 那次执行后的房间；没有逐命令信息就退回 fallback。"""
    cmds_l = [str(c).strip().lower() for c in (cmds or [])]
    want = str(cmd_name).strip().lower()
    for i, c in enumerate(cmds_l):
        if c == want or c.startswith(want + " "):
            try:
                loc = (results or [])[i].get("loc")
            except Exception:
                loc = ""
            return str(loc or fallback)
    return fallback


def learn_supply(world, st, before, cmds, allout, results=None):
    """从 fill/drink/get 的真实结果学习水源、食物点；unknown 不改事实。

    R1：`results` 给了就用**执行 fill 那条命令时所在的房间**，不再用整批结束房间。
    （12:01 之后发现：批次里先走再灌，会把水记到错误的房间。）
    """
    pre, post = st.get("hp_num") or {}, before.get("hp_num") or {}
    pre_inv = [str(x).lower() for x in (st.get("inventory") or [])]
    post_inv = [str(x).lower() for x in (before.get("inventory") or [])]
    ev = supply_evidence(cmds, allout)
    filled = ev["fill"] == "ok"
    got_food = any(str(c).lower().startswith("get") for c in (cmds or [])) and len(post_inv) > len(pre_inv)
    loc = before.get("location") or st.get("location")
    fill_loc = _cmd_loc(results, cmds, "fill", loc)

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
        # M11：fill 失败只是「这间房不能直接 fill」，不是「没有水源」。
        # 保留 what/evidence，只把 fill_ok 降级；没有正向事实时才退回 denied。
        try:
            places.mark_fill_failed("water", loc, why="fill: 这里没有地方可以装水")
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
        places.set_here(world, "water", fill_loc)
        try:
            places.learn("water", fill_loc, source="confirmed", conf=1.0)
            from aqi.mind import info as _info
            _info.learn_place("water_location", "water", fill_loc)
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

# 身体效果动作（喝/吃）当轮读不到新鲜 hp 时，先记 pending；
# 下一帧 body_fresh 且 body_at 比动作新，再按 delta 确认。
PENDING_CONFIRM = "pending_confirm"
PENDING_CONFIRM_TTL = 1800.0
EFFECT_FIELDS = {"drink": "water", "he": "water", "eat": "food"}


def effect_field(cmd):
    """这条命令影响身体哪个字段；只认喝/吃，不猜别的。"""
    head = str(cmd or "").strip().split()[0].lower() if str(cmd or "").strip() else ""
    return EFFECT_FIELDS.get(head, "")


def queue_confirm(world, cmd, before, now=None):
    """当轮没有可判 delta：记下动作前的字段值，等下一帧新鲜观测。

    同一字段只保留最新一条：旧条目不再确认，避免两次喝水被合并学习。
    """
    field = effect_field(cmd)
    if not field:
        return None
    hp = dict((before or {}).get("hp_num") or {})
    val = hp.get(field)
    if val is None:
        return None
    now = time.time() if now is None else now
    pend = dict((world or {}).get(PENDING_CONFIRM) or {})
    ent = {"cmd": str(cmd)[:40], "field": field, "value": int(val),
           "at": now, "loc": str((before or {}).get("location") or "")[:40]}
    pend[field] = ent
    world[PENDING_CONFIRM] = pend
    return ent


def confirm_pending(world, st, now=None):
    """下一帧新鲜观测到了：按字段 delta 确认 pending；不写假成功。"""
    pend = dict((world or {}).get(PENDING_CONFIRM) or {})
    if not pend:
        return []
    now = time.time() if now is None else now
    body_at = float((st or {}).get("body_at") or 0)
    fresh = bool((st or {}).get("body_fresh"))
    out = []
    changed = False
    for field, ent in list(pend.items()):
        try:
            age = now - float(ent.get("at") or 0)
        except Exception:
            age = PENDING_CONFIRM_TTL + 1
        if age > PENDING_CONFIRM_TTL:
            pend.pop(field, None); changed = True
            continue
        if not fresh or body_at <= float(ent.get("at") or 0):
            continue
        cur = ((st or {}).get("hp_num") or {}).get(field)
        try:
            before_v = int(ent.get("value"))
            delta = int(cur) - before_v
        except Exception:
            continue
        if delta <= 0:
            # 新鲜帧也没涨：未知，不是失败；丢弃且不学习
            pend.pop(field, None); changed = True
            out.append({"cmd": ent.get("cmd", ""), "ok": False, "known": False,
                        "pending": False, "changes": {},
                        "field": field, "at": ent.get("at")})
            continue
        res = {"cmd": ent.get("cmd", ""), "ok": True, "known": True,
               "pending": False, "changes": {field: (before_v, int(cur))},
               "field": field, "at": ent.get("at")}
        try:
            from aqi.memory import actions as _actions
            _actions.note(ent.get("cmd", ""), True, "", res["changes"])
        except Exception:
            pass
        try:
            facade.remember_action(ent.get("cmd", ""), ok=True, known=True,
                                   changes=res["changes"], loc=ent.get("loc") or "")
        except Exception:
            pass
        pend.pop(field, None); changed = True
        out.append(res)
    if changed:
        # brain._merge_world 是合并语义：pop 删不掉磁盘旧键（见 guidance.clear 同款教训）。
        # 所以留空 tombstone，下一次读到的就是“没有待确认”。
        world[PENDING_CONFIRM] = pend if pend else {}
    return out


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

def appraisal_ops(turn_ok, progress_ok):
    """原有动作情绪数值的纯计算，供即时消费和固定输入恢复共用。"""
    changes = []
    if progress_ok:
        changes.extend([("play", 0.03, "做到了一点"), ("seeking", 0.02, "还有得做")])
    if not turn_ok:
        changes.append(("panic", 0.02, "没完全做成"))
        if not progress_ok:
            changes.append(("fear", 0.01, "卡住了"))
    return [{"op": "feel", "args": {"system": k, "delta": v, "why": why}}
            for k, v, why in changes]


def learn_appraisal(world, results, turn_ok, progress_ok):
    """动作结果→情绪：只按 outcome，不按具体命令/词表。"""
    from aqi.core import runtime
    if runtime.database_states() and results is not None:
        from aqi.game.turn import turn_status
        from aqi.game.events import project_social_input
        status = turn_status(results)
        turn_ok, progress_ok = not status["failures"], status["progress_ok"]
        project_social_input(results, "mud.action.appraisal.v1",
                             {"turn_ok": turn_ok, "progress_ok": progress_ok})
        world["appraisal"] = {"turn_ok": bool(turn_ok), "progress_ok": bool(progress_ok),
                              "n": len(results)}
        return world["appraisal"]
    try:
        if results is not None:
            from aqi.game.turn import turn_status
            status = turn_status(results)
            turn_ok, progress_ok = not status["failures"], status["progress_ok"]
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

def learn_action_effects(world, st, before, ok, cmds, allout, progress_ok=None,
                         results=None):
    """成功/失败带来的行为、教训、意图进展、饱足、饮水收益。

    results 存在时，所有强化/惩罚只认逐命令 known；未知既不奖也不罚。
    ok/progress_ok 仅用于不传 results 的旧接口兼容。
    """
    progress_ok = ok if progress_ok is None else bool(progress_ok)
    from aqi.game.result import learning_results
    rows = learning_results(cmds, results, ok=ok, raw=allout,
                            loc=before.get("location") or "")
    successful = [r for r in rows if r["known"] and r["ok"]]
    failed = [r for r in rows if r["known"] and not r["ok"]]
    succeeded_cmds = [r["cmd"] for r in successful]
    complete = bool(rows) and len(successful) == len(rows)
    try:
        if complete and not world.get("plan") and len(cmds or []) >= 2:
            from aqi.mind import behavior as _bh, intentions as _I
            _it = _I.current()
            _goal = (_it or {}).get("goal") or ((world.get("quest") or {}).get("name")
                                                or ("在" + (before.get("location") or "")))
            _bh.record(_goal, cmds, state=st, world=world)
    except Exception:
        pass
    try:
        for failed_row in failed:
            from aqi.memory import lessons as _ls
            cmd = failed_row["cmd"]
            raw = failed_row.get("raw") or ""
            _ls.record(cmd, raw, failed_row.get("loc") or before.get("location") or "")
            from aqi.mind import intentions as _I
            _it = _I.current()
            if _it and _it.get("next") and str(cmd).strip() == str(_it["next"]).strip():
                _kind = "info" if re.search(r"不知道|没听说|打听|问", raw) else "ability"
                _I.fail(_it["id"], raw[:60], _kind)
    except Exception:
        pass
    try:
        _eats = sum(1 for c in succeeded_cmds if c.lower().startswith("eat "))
        _all_eats = sum(1 for c in (cmds or []) if c.lower().startswith("eat "))
        if _eats and _eats == _all_eats:
            from aqi.mind import outcome as _oc
            _oc.learn_food(st.get("hp_num"), before.get("hp_num"), _eats)
    except Exception:
        pass
    try:
        from aqi.mind import intentions as _I, outcome as _oc
        _it = _I.current() if successful else None
        if _it:
            _pr = 0.0
            for _c in succeeded_cmds:
                _pr = max(_pr, _oc.progress_toward(_c, st, world, _it))
            _newp = min(1.0, float(_it.get("progress", 0)) + _pr * 0.25)
            _nxt = _it.get("next")
            if _nxt and any(str(_c).strip() == str(_nxt).strip() for _c in succeeded_cmds):
                _nxt = ""
            _I.touch(_it["id"], progress=_newp, next_step=_nxt,
                     note=("做了 " + " → ".join(succeeded_cmds))[:40])
            if complete and _pr > 0 and _newp >= 0.9:
                _I.complete(_it["id"], "做成了")
    except Exception:
        pass
    try:
        from aqi.mind import needs as _nd
        if results is not None:
            # 有逐命令结果时，只认 known+ok；批次 progress_ok 不能替未知作证。
            for _r in successful:
                _l = str(_r.get("cmd") or "").lower()
                if _l.startswith("drink") or _l.startswith("he "):
                    _nd.satisfy("water", 0.4)
                elif _l.startswith("eat"):
                    _nd.satisfy("food", 0.5)
                elif _l.startswith("sleep"):
                    _nd.satisfy("sleep", 0.8)
        elif progress_ok:
            # 兼容旧调用（没有 results 的测试/离线路径）：保留原批次行为。
            for _c in (cmds or []):
                _l = _c.lower()
                if _l.startswith("drink") or _l.startswith("he "):
                    _nd.satisfy("water", 0.4)
                elif _l.startswith("eat"):
                    _nd.satisfy("food", 0.5)
                elif _l.startswith("sleep"):
                    _nd.satisfy("sleep", 0.8)
    except Exception:
        pass
    try:
        _drinks = sum(1 for c in succeeded_cmds if c.lower().startswith(("drink ", "he ")))
        _all_drinks = sum(1 for c in (cmds or []) if c.lower().startswith(("drink ", "he ")))
        if _drinks and _drinks == _all_drinks:
            from aqi.body import containers as _ct
            _g = _ct.learn_sip_gain(st.get("hp_num"), before.get("hp_num"), _drinks)
            if _g:
                world["sip_gain"] = _g
    except Exception:
        pass
    try:
        # 逐命令效果由 _record 的 turn_results 学习；这里只在没有逐命令结果时兜底
        if results is None and complete and len(cmds or []) == 1 and not world.get("last_command_results"):
            from aqi.mind import effects
            effects.observe(cmds[0], st, before)
    except Exception:
        pass
    try:
        from aqi.mind import explore as _ex
        _ex.visit(before.get("location") or before.get("room") or "")
    except Exception:
        pass
