def on_action(ctx, action, result, state, room="", ok=True):
    skills = (ctx or {}).get("skills")
    if not skills: return None
    cmd = (action or {}).get("cmd") if isinstance(action, dict) else str(action)
    if not cmd: return None
    try:
        _c = str(cmd or "").strip()
        # M16/P1-7：skills 的契约是“命令”，不是中文计划。旧守卫只按空格
        # 分词，中文整句（无空格）会整条写进 skills。
        if "→" in _c or len(_c) > 30:
            return
        if any(ch in _c for ch in "，。；！？、"):
            return
        if len(_c.split()) > 4:
            return
        skills.record(_c, (action or {}).get("goal", "") if isinstance(action, dict) else "", bool(ok))
        return cmd
    except Exception:
        return None
