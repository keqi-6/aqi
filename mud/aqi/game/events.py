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
    try:
        if ok and what:
            from aqi.core import runtime
            from aqi.memory import memories
            imp = float((runtime.load("last_appraisal", {}) or {}).get("importance") or 0.4)
            memories.remember(f"在{loc}：{what}", min(1.0, imp))
    except Exception:
        pass
