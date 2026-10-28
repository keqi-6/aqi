"""一回合：LLM 选择 → 清理命令 → 建立计划 → 执行 → 判定。"""
import re, time

def take(st, world, drv, pending, hint, heard, pathmem, send, observe):
    from aqi.mind import mind, plan as plan_mod, tasks
    from aqi.game.commands import sanitize
    from aqi.game.action_runner import run_commands
    from aqi.game.result import judge
    import bus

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
    if act == "say" and d.get("text"):
        send("say " + str(d["text"])[:80])
        world["last_talk_ts"] = time.time()
        return True, what, st, [], ""
    if act != "mud" or not (d.get("plan") or d.get("cmd")):
        bus.push("mud", "idle", d.get("think", "")[:60])
        return False, what, st, [], ""

    cmds = sanitize(d.get("plan") or [d.get("cmd")], st, world)[:5]
    cands = world.get("candidates") or []
    world["cand_used"] = [c for c in cmds if c in [x["cmd"] for x in cands]]
    try:
        sel = next((c for c in cands if c.get("cmd") == cmds[0]), None)
        if sel and len(sel.get("plan_steps") or []) > 1:
            plan_mod.set(world, sel["plan_steps"][1:], goal=sel.get("goal") or sel.get("why", ""), need=sel.get("need", ""))
    except Exception:
        pass
    if not cmds:
        return False, what, st, [], ""
    try:
        _d, step = tasks.peek()
        if step and cmds and cmds[0].lower() == str(step).lower():
            tasks.advance()
    except Exception:
        pass
    before, allout, results = run_commands(cmds, st, world, send, observe)
    ok = bool(results) and all(r.get("ok") for r in results)
    if results:
        world["turn_results"] = results
        first = results[0]
        world["last_result"] = {"cmd": first["cmd"], "ok": first["ok"], "error": first["error"],
                                "changes": first["changes"], "raw": allout[-300:]}
    return ok, " → ".join(cmds), before, cmds, allout
