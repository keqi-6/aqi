"""执行一批命令：只负责发送、解析回显副作用、观察结束状态。"""
import re

def run_commands(cmds, st, world, send, observe):
    from aqi.game.result import judge
    allout = ""
    results = []
    prev = st
    for c in (cmds or []):
        _o = send(c[:40])
        allout += _o
        try:
            after, _ = observe(full=True)
        except Exception:
            after = prev
        _r = judge(c, prev, after, _o)
        results.append({"cmd": c, "ok": _r.ok, "error": _r.error,
                        "changes": _r.changes, "raw": (_o or "")[-500:]})
        prev = after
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
                    from aqi.mind import guidance
                    if not guidance.active(world):
                        guidance.learn_from_answer(world, _o, st)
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
                                navigation.learn("water", _pl)
                                from aqi.mind import info as _info_w
                                _info_w.learn_place("water_location", "water", _pl)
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
