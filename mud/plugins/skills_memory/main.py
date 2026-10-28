def on_action(ctx, action, result, state, room="", ok=True):
    skills = (ctx or {}).get("skills")
    if not skills: return None
    cmd = (action or {}).get("cmd") if isinstance(action, dict) else str(action)
    if not cmd: return None
    try:
        _c = str(cmd or "").strip()
        if "→" in _c or len(_c.split()) > 4:
            return
        skills.record(_c, (action or {}).get("goal", "") if isinstance(action, dict) else "", bool(ok))
        return cmd
    except Exception:
        return None
