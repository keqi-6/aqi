import affect

def on_action(ctx, action, result, state, room="", ok=True):
    hp = (state or {}).get("hp_num") or {}
    if ok: affect.apply(0.05, 0.03, "做成了事")
    else:  affect.apply(-0.04, -0.02, "没做成")
    if (hp.get("water") or 999) < 10 or (hp.get("food") or 999) < 10:
        affect.apply(-0.05, 0.02, "又渴又饿")
    return affect.current()
