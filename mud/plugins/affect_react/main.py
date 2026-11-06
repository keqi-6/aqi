from aqi.social import affect
from aqi.core import runtime, presence

def on_action(ctx, action, result, state, room="", ok=True):
    """情绪跟着"需求有没有被满足"走，不跟着动作次数走。"""
    a = action if isinstance(action, dict) else {}
    pre = a.get("pre") or {}
    post = a.get("post") or (state or {}).get("hp_num") or {}
    if runtime.database_states():
        from aqi.game.events import project_social_input
        if not a.get("events"):
            raise presence.RunStopped("storage_fault", "affect plugin lacks event references")
        project_social_input(a["events"], "mud.plugin.affect_react.v1",
                             {"pre": pre, "post": post, "ok": bool(ok)}, room)
    else:
        for op in affect.action_ops(pre, post, ok):
            affect.apply(**op["args"])
    return affect.current()
