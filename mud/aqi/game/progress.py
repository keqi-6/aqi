"""动作后的进度：承诺、自主意图、任务推进。"""
import re

def record_progress(world, st, before, ok, what, cmds, allout, loc="", results=None):
    from aqi.game.result import learning_results
    rows = learning_results(cmds, results, ok=ok, raw=allout, loc=loc)
    successful = [r for r in rows if r["known"] and r["ok"]]
    ok = bool(rows) and len(successful) == len(rows)
    try:
        from aqi.social import commitments
        for r in successful:
            commitments.match_action([r["cmd"]], r.get("loc") or before.get("location") or st.get("location") or "")
    except Exception:
        pass
    try:
        if ok:
            from aqi.mind import autonomy
            _w = what or ""
            for i in autonomy.intents():
                t = i["text"]
                if t[:4] and (t[:4] in _w or _w[:4] in t):
                    autonomy.close_intent(t)
                    import bus
                    bus.push("mud", "intent_done", t[:40])
                    break
    except Exception:
        pass
    try:
        q = world.get("quest") or {}
        if ok and q.get("has_task") and not q.get("action"):
            world["jq_ts"] = 0
        if ok and re.search(r"干的不错|奖励|任务完成|完成.*任务", allout or ""):
            world["jq_ts"] = 0
    except Exception:
        pass
    try:
        from aqi.mind import questflow as _qf
        qa = (world.get("quest") or {}).get("action") or ""
        matched = [r for r in successful if qa and _qf.same(r["cmd"], qa)]
        if (matched
                and not re.search(r"什么？|你不能|没有这样|对不起|不知道", matched[0].get("raw") or "")):
            tops = (world.get("quest") or {}).get("topics") or []
            done = True
            if tops:
                try:
                    from aqi.social import npc_ask as _na
                    cmd = matched[0]["cmd"]
                    who = cmd[4:].split(" about ")[0].strip() if cmd.lower().startswith("ask ") else ""
                    done = all(t in set(_na.topics(who) or []) for t in tops)
                except Exception:
                    done = True
            if done:
                if str(qa).lower().startswith("follow "):
                    from aqi.mind import follow as _fw
                    _fw.start(world, qa[7:].strip())
                else:
                    _qf.note_action(world, qa)
                    try:
                        import bus
                        bus.push("mud", "quest", "任务推进：" + str(world.get("jq_hint") or qa)[:60],
                                 loc, type="task", salience=0.8)
                    except Exception:
                        pass
                    world.setdefault("notices", []).append("这一步做完了，回 jq 看看下一步/复命")
    except Exception:
        pass
    return {"jq_ts": world.get("jq_ts"), "quest": world.get("quest")}
