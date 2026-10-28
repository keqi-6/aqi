"""常驻状态：身体/守护/心跳/QQ 的单一判定，不伪造在线。"""


def compute(body_ok=False, daemon_ok=False, cycle_age_s=None, qq_ok=False,
            room="", last_activity=None):
    body_ok = bool(body_ok)
    daemon_ok = bool(daemon_ok)
    fresh = cycle_age_s is not None and float(cycle_age_s) <= 1800
    if body_ok and daemon_ok and fresh:
        state = "online"
    elif body_ok or daemon_ok:
        state = "partial"
    else:
        state = "offline"
    if state == "online":
        label = "常驻中"
    elif state == "partial":
        label = "部分可用"
    else:
        label = "不在线"
    return {"state": state, "label": label,
            "body_ok": body_ok, "daemon_ok": daemon_ok,
            "cycle_age_s": (int(cycle_age_s) if cycle_age_s is not None else None),
            "heartbeat_fresh": fresh, "qq_ok": bool(qq_ok),
            "room": room or "", "last_activity": last_activity}
