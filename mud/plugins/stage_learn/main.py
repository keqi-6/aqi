from aqi.memory import actions
def stage_learn(ctx, state, world, action, result, ok):
    cmd = (action or {}).get("cmd") if isinstance(action, dict) else str(action)
    if not cmd: return None
    raw = (result or {}).get("raw", "") if isinstance(result, dict) else str(result or "")
    diff = (state or {}).get("changes") or {}
    actions.note(cmd, bool(ok), raw, diff)
    return cmd
