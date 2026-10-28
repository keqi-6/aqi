"""动作后的事件发布：总线、工作区、情景记忆。"""
def publish_action(world, ok, what, cmds, loc, allout=""):
    try:
        import bus
        bus.push("mud", "act", f"{what} -> {'ok' if ok else 'idle'}", loc, type="action", salience=0.4)
    except Exception:
        pass
    try:
        if what:
            from aqi.mind import workspace
            workspace.offer("mud", what or "在江湖里", 0.5, "mud")
    except Exception:
        pass
def remember_results(world, results, loc=""):
    """逐命令写情景；旧 publish_action 的整轮聚合写退役，避免双写。"""
    from aqi.memory import facade
    n = 0
    for r in (results or []):
        if not isinstance(r, dict):
            continue
        try:
            if facade.remember_action(
                    r.get("cmd"), ok=bool(r.get("ok")),
                    known=bool(r.get("known", False)),
                    changes=r.get("changes") or {}, raw=r.get("raw") or "",
                    loc=loc):
                n += 1
        except Exception:
            continue
    return n
