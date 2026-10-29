"""执行一批命令：只负责发送、解析回显副作用、观察结束状态。"""
import re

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

def run_commands(cmds, st, world, send, observe):
    from aqi.game.result import judge
    allout = ""
    results = []
    prev = st
    for c in (cmds or []):
        _o = send(c[:40])
        allout += _o
        try:
            after, _ = observe(full=_needs_full(c))
        except Exception:
            after = prev
        _r = judge(c, prev, after, _o)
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
        results.append({"cmd": c, "ok": _r.ok, "known": _r.known, "error": _r.error,
                        "changes": _r.changes, "raw": (_o or "")[-500:]})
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
    before = prev
    return before, allout, results
