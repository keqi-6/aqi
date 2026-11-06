"""一回合：LLM 选择 → 清理命令 → 建立计划 → 执行 → 判定。"""
import re, time


def turn_status(results):
    """整轮是否“没有已知失败” + 是否至少有一动作被证实推进。

    unknown（known=False）不是 failure：没观测到 delta 只说明“不知道”，
    不能据此写教训、触发 panic，也不能冒充成功。
    """
    rs = list(results or [])
    known = [r for r in rs if bool(r.get("known", True))]
    unknown = [r for r in rs if r.get("known") is False]
    failures = [r for r in known if not bool(r.get("ok"))]
    return {"turn_ok": bool(rs) and not failures,
            "progress_ok": any(bool(r.get("ok")) for r in known),
            "known": len(known), "unknown": len(unknown), "failures": len(failures)}


def take(st, world, drv, pending, hint, heard, pathmem, send, observe):
    from aqi.mind import mind, plan as plan_mod
    from aqi.game.commands import sanitize
    from aqi.game.action_runner import run_commands, send_recorded
    from aqi.game.result import judge
    import bus

    planned = False
    if (world.get("plan") or {}).get("source") != "mind":
        # 旧程序 plan / 无来源 plan 不再执行；只有心智承诺的 plan 可以跳过 LLM
        plan_mod.clear(world)
    if plan_mod.active(world) and not plan_mod.valid(world, st.get("location") or ""):
        plan_mod.clear(world)
    if plan_mod.active(world):
        nxt = plan_mod.next_step(world)
        exits = st.get("exits") or []
        try:
            from aqi.world import map as _wm
            _usable = bool(nxt and " " in str(nxt) and
                           _wm.step_usable(_wm.load(), st.get("location") or "", nxt))
        except Exception:
            _usable = False
        if nxt and (not exits or nxt in exits or _usable):
            d = {"think": "按计划走", "action": "mud", "cmd": nxt}
            planned = True
        else:
            plan_mod.clear(world)
    if not planned:
        d = mind.decide(st, world, drv,
                        memory=(hint or "") + ("\n" + pathmem if pathmem else ""),
                        recent=world.get("last_out", ""), heard=heard)
    world["think"] = d.get("think", "")
    act = d.get("action")
    what = d.get("think", "")[:40] or str(d.get("cmd", ""))[:30]
    try:
        cmds_now = d.get("plan") or [d.get("cmd")]
        txt = (what or "") + str(d.get("think", ""))
        for o in (world.get("opportunities") or []):
            if o.get("kind") not in ("intent", "explore", "talk", "try"):
                continue
            if (o.get("cmd") and any(o["cmd"] in c for c in cmds_now)) or \
               (o.get("text", "")[:6] and o["text"][:6] in txt):
                world["self_choice_ts"] = time.time()
                break
    except Exception:
        pass
    from aqi.core.envelope import Envelope
    from aqi.core.router import route as _route

    def _drop(kind, text):
        r = _route(Envelope(target="mud", kind=kind, text=text), "mud")
        if not r["ok"]:
            world["route_drop"] = {"kind": kind, "text": str(text)[:80], "reason": r["reason"]}
            return False
        return True

    if act == "say" and d.get("text"):
        _txt = str(d["text"])[:80]
        if not _drop("say", _txt):
            return False, what, st, [], ""
        from aqi.core import presence
        cmds, results = ["say " + _txt], []
        row = send_recorded(cmds[0], world, send, results)
        # 已知发送正文的字面回显不能作为协议错误；完整raw仍保留在来源记录中。
        judged = judge(cmds[0], st, st, row["raw"].replace(_txt, ""))
        row.update(known=judged.known, ok=judged.ok, error=judged.error,
                   changes=judged.changes, loc=st.get("location") or "", stage="judged")
        status = turn_status(results)
        world.update(turn_results=results, last_command_results=results,
                     last_result=dict(row), turn_ok=status["turn_ok"],
                     progress_ok=status["progress_ok"])
        world["last_talk_ts"] = time.time()
        presence.checkpoint()
        return status["turn_ok"], what, st, cmds, row["raw"]
    _dest = str(d.get("dest") or "").strip()
    _dest_steps = []
    if act == "mud" and _dest and not (d.get("plan") or d.get("cmd")):
        try:
            from aqi.mind import route as _rt
            _seq = _rt.steps(st.get("location") or "", _dest)
            if not _seq:
                # R4：整段需要多条 candidate 时，先走一段到第一条 candidate，
                # 执行完再观察/重规划；不整段盲走，也不直接放弃。
                _seq = _rt.probe_step(st.get("location") or "", _dest)
            _dest_steps = [x[0] for x in _seq]
            if _dest_steps:
                d["plan"] = [_dest_steps[0]]
            else:
                world.setdefault("notices", []).append("不知道怎么去" + _dest)
        except Exception:
            _dest_steps = []

    if act != "mud" or not (d.get("plan") or d.get("cmd")):
        bus.push("mud", "idle", d.get("think", "")[:60])
        return False, what, st, [], ""

    cmds = sanitize(d.get("plan") or [d.get("cmd")], st, world)[:5]
    for _c in cmds:
        if not _drop("action", _c):
            return False, what, st, [], ""
    cands = world.get("candidates") or []
    world["cand_used"] = [c for c in cmds if c in [x["cmd"] for x in cands]]
    if not cmds:
        return False, what, st, [], ""
    # P3：不再从候选 plan_steps / route_steps 自动建 plan；只有 mind 的 dest 承诺
    before, allout, results = run_commands(cmds, st, world, send, observe)
    _loc_after = st.get("location") or ""
    for _r in reversed(results or []):
        _ch = (_r.get("changes") or {}).get("location")
        if isinstance(_ch, (list, tuple)) and len(_ch) == 2:
            _loc_after = _ch[1] or _loc_after
            break
    if _dest_steps:
        _moved = bool(_loc_after) and _loc_after != (st.get("location") or "")
        if len(_dest_steps) > 1 and results and (results[0].get("ok") or _moved):
            plan_mod.set(world, _dest_steps[1:], goal=_dest, need="dest",
                         origin=_loc_after, target=_dest, source="mind")
        else:
            plan_mod.clear(world)
    stt = turn_status(results)
    ok = stt["turn_ok"]
    if planned:
        if results and all(r.get("known", True) and r.get("ok") for r in results):
            plan_mod.advance(world, _loc_after)
        else:
            plan_mod.clear(world)
    if results:
        world["turn_results"] = results
        world["turn_ok"] = stt["turn_ok"]
        world["progress_ok"] = stt["progress_ok"]
        world["last_command_results"] = results[-8:]
        pick = next((r for r in results if not r.get("ok")), results[0])
        world["last_result"] = {"cmd": pick.get("cmd", ""), "ok": pick.get("ok"),
                                "error": pick.get("error", ""),
                                "changes": pick.get("changes", {}), "raw": allout[-300:]}
    return ok, " → ".join(cmds), before, cmds, allout
