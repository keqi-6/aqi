"""执行一批命令：只负责发送、解析回显副作用、观察结束状态。"""
import re
import time
from uuid import uuid4
from aqi.core import presence

# 只有可能改变背包的命令才需要 full（look+hp+i）；移动/问话只需要 look+hp。
_FULL_VERBS = ("get", "eat", "drink", "fill")


def _record_npc_hint(world, nu, place):
    """NPC 的回答是“听说”，不是地图事实；只记候选，不写 places。

    一手：pkuxkx feature/liquid.c:86-100 —— 能否装水只取决于房间 resource/water。
    """
    if world is None or not nu or not place or not nu.get("is_water"):
        return None
    hint = {"place": str(place), "note": str(nu.get("note") or "")[:80]}
    world["npc_water_hint"] = hint
    return hint


def _needs_full(cmd):
    return str(cmd or "").strip().split()[0].lower() in _FULL_VERBS


def _apply_confirmed(results, conf):
    """把已确认的结果贴回同一回合里对应的 pending 条目（按字段+时间）。"""
    for pr in (results or []):
        if not pr.get("pending"):
            continue
        hit = next((x for x in (conf or [])
                    if x.get("field") == pr.get("pending_field")
                    and abs(float(x.get("at") or 0)
                            - float(pr.get("pending_at") or 0)) < 1e-6), None)
        if hit:
            pr.update({"ok": hit["ok"], "known": hit["known"],
                       "pending": False, "changes": hit.get("changes") or {}})
    return results


def _baseline_with_confirmed(prev, conf):
    """后一条命令的 judge 基线要补上已确认的效果，避免抢前一条的 delta。"""
    if not conf:
        return prev
    out = dict(prev or {})
    hp = dict(out.get("hp_num") or {})
    for c in conf:
        for field, pair in (c.get("changes") or {}).items():
            try:
                hp[field] = pair[1]
                out[field] = pair[1]
            except Exception:
                pass
    out["hp_num"] = hp
    return out


def send_recorded(cmd, world, send, results):
    """共用发送边界：编号先落检查点，回显原文后落检查点；不重发命令。"""
    presence.boundary()
    row = {"cmd": cmd, "known": False, "ok": False, "raw": "",
           "stage": "prepared", "changes": {},
           "event_id": uuid4().hex, "observed_at": time.time()}
    results.append(row)
    if presence.active():
        world["last_command_results"] = results
        presence.checkpoint()
    raw = send(cmd)
    row.update(raw=raw or "", stage="received")
    presence.checkpoint()
    return row


@presence.finish_call
def run_commands(cmds, st, world, send, observe):
    from aqi.game.result import judge
    allout = ""
    results = []
    controlled = presence.active()
    if controlled:
        world["last_command_results"] = results
    prev = st
    for c in (cmds or []):
        partial = send_recorded(c, world, lambda cmd: send(cmd[:40]), results)
        event_id, observed_at = partial["event_id"], partial["observed_at"]
        _o = partial["raw"]
        allout += _o
        try:
            after, _ = observe(full=_needs_full(c))
        except Exception:
            after = prev
        if controlled:
            world["last_state"] = after
            presence.checkpoint()
        try:
            from aqi.game.learning import confirm_pending
            _conf = confirm_pending(world, after)
        except Exception:
            _conf = []
        if _conf:
            _apply_confirmed(results, _conf)
        _judge_prev = _baseline_with_confirmed(prev, _conf)
        _r = judge(c, _judge_prev, after, _o)
        if controlled:
            partial.update(known=_r.known, ok=_r.ok, error=_r.error,
                           changes=_r.changes, stage="judged",
                           loc=str((after or {}).get("location") or ""))
            presence.checkpoint()
        _pending = False
        _pfield, _pat = "", 0.0
        if (not _r.known) and not _r.error:
            # 当轮没有可判 delta：喝/吃先记 pending，下一帧新鲜 hp 再确认。
            # 不在这里判成功；也不把“没看到变化”写成失败。
            try:
                from aqi.game.learning import effect_field, queue_confirm
                if effect_field(c):
                    _ent = queue_confirm(world, c, prev)
                    if _ent:
                        _pending = True
                        _pfield, _pat = _ent["field"], _ent["at"]
            except Exception:
                _pending = False
        try:
            from aqi.game.learning import learn_trade
            learn_trade(world, prev, after, c)
        except Exception:
            pass
        try:
            _w = str(c).strip().lower()
            if _r.ok and any(_w.startswith(x) for x in ("eat", "drink", "fill", "get")):
                from aqi.mind import habits
                habits.learn(c, prev, world)
        except Exception:
            pass
        result = {"cmd": c, "ok": _r.ok, "known": _r.known, "error": _r.error,
                        "event_id": event_id, "observed_at": observed_at,
                        "pending": _pending,
                        "pending_field": _pfield, "pending_at": _pat,
                        # R1：这条命令执行后所在的房间，供记忆/水源按命令归属
                        "loc": str((after or {}).get("location") or ""),
                        "changes": _r.changes, "raw": _o or ""}
        if controlled:
            partial.update(result, stage="judged")
            presence.checkpoint()
        else:
            results[-1] = result
        prev = after
        # 通用出口校正：动作后 look 的 exits 决定边是否仍可用；不写死门/方向/秒数
        try:
            _loc = (prev or {}).get("location") or ""
            _exits = (prev or {}).get("exits")
            if _loc and isinstance(_exits, list):
                from aqi.world import map as _wm
                _m = _wm.load()
                _wm.sync_exits(_m, _loc, _exits)
                _wm.save(_m)
        except Exception:
            pass
        # ask 目标不在场：允许试一次，但不继续后面的 ask，避免整轮浪费
        if c.lower().startswith("ask ") and " about " in c and any(
                k in (_o or "") for k in ("这里没有这个人", "没有这个人", "此人不在")):
            break
        try:
            if any(k in _o for k in ("获得", "得到", "奖励", "给你")):
                from aqi.mind import jqexp
                jqexp.on_reward()
        except Exception:
            pass
        try:
            if c.strip().lower().startswith("help "):
                from aqi.mind import learn_cmd
                learn_cmd.record(c.split(maxsplit=1)[1], _o)
            if c.strip().lower() in ("score", "skills"):
                from aqi.mind import progress
                progress.mark_scan()
            if c.strip().lower() == "jq":
                world["jq_ts"] = 0
        except Exception:
            pass
        try:
            if c.lower().startswith("ask ") and " about " in c:
                _parts = c.split(" about ", 1)
                _npc = _parts[0][4:].strip()
                _topic = _parts[1].strip()
                from aqi.social import npc_ask
                npc_ask.parse(_npc, _topic, _o)
                try:
                    # NPC 口述路线是“听说”，不是她的决定：记下来，走不走由 LLM 定
                    from aqi.mind import guidance
                    _hint = guidance.parse_hint(_o, st, world)
                    if _hint:
                        world["route_hint"] = _hint
                except Exception:
                    pass
                try:
                    from aqi.mind import understand, navigation
                    _nu = understand.parse("npc", _o, st, world)
                    if _nu:
                        world["npc_hint"] = _nu.get("note") or _nu.get("about") or ""
                        _pl = _nu.get("place") or ""
                        if _pl:
                            try:
                                _qa = (world.get("quest") or {}).get("action") or ""
                                if _qa.lower().startswith("ask ") and " about " in _qa:
                                    _tgt = _qa.split()[1]
                                    world.setdefault("npc_places", {})[_tgt] = _pl
                                    from aqi.mind import info as _info_q
                                    _info_q.learn_place("npc:" + _tgt, "npc", _pl)
                            except Exception:
                                pass
                            if _nu.get("is_water"):
                                # 15:06 真现场：伙计回“没有印象”，is_water 仍为真；
                                # 旧代码把药铺写成水源。这里只记“听说”。
                                _record_npc_hint(world, _nu, _pl)
                            if _nu.get("is_shop"):
                                navigation.learn("shop", _pl)
                            if _nu.get("is_bed"):
                                _ev = (_pl + " " + str(_nu.get("note") or "") + " " + str(_nu.get("about") or ""))
                                if _pl and any(w in _ev for w in ("厢房", "客房", "客栈", "床", "卧房")):
                                    from aqi.mind import info as _info3
                                    _info3.learn_bed(_pl)
                                else:
                                    world["bed_hint"] = _pl or _nu.get("note") or ""
                except Exception:
                    pass
        except Exception:
            pass
        try:
            from aqi.body import containers
            _w = c.split()[0].lower()
            if _w in ("fill", "zhuang") and len(c.split()) > 1:
                containers.on_fill(c.split()[1], allout)
            elif _w in ("drink", "he") and len(c.split()) > 1:
                containers.on_drink(c.split()[1], allout)
            containers.from_look(allout)
        except Exception:
            pass
        if c.lower().startswith("help "):
            try:
                from aqi.memory import actions
                actions.learn_help(c.split()[1], allout)
            except Exception:
                pass
    # 回合末的“回头看一眼”：只有喝/吃还没确认时才补一次真实观测。
    # 这不是等待，也不是替她行动；效果本来要在心跳/下一帧才看得见。
    if (any(r.get("pending") for r in (results or []))
            and isinstance(prev, dict) and "body_fresh" in prev):
        try:
            from aqi.game.learning import confirm_pending
            if prev.get("body_fresh"):
                # 最后一条命令的观测已经是新鲜帧：直接用它确认，别再读一次 hp。
                _settle = prev
                _confirmed = confirm_pending(world, _settle)
            else:
                _settle, _ = observe(full=False)
                _confirmed = confirm_pending(world, _settle)
            _apply_confirmed(results, _confirmed)
            for _pr in results:
                if not _pr.get("pending"):
                    continue
                # 还没新鲜帧：继续等下一轮；若同字段已被后来的动作顶掉，
                # 这条就不再确认（按未知收尾，不重复学习）。
                from aqi.game.learning import PENDING_CONFIRM
                _nowp = ((world or {}).get(PENDING_CONFIRM) or {}).get(
                    _pr.get("pending_field")) or {}
                if str(_nowp.get("at") or "") != str(_pr.get("pending_at") or ""):
                    _pr.update({"pending": False})
            prev = _settle
        except Exception:
            pass
    before = prev
    if controlled:
        presence.checkpoint()
    return before, allout, results
