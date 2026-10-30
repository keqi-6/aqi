"""动作后的事件发布：总线、工作区、情景记忆。"""
from aqi.memory import facade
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
    """逐命令写情景；旧 publish_action 的整轮聚合写退役，避免双写。

    R1：地点优先用**每条命令自己的** `loc`（执行后的房间），只有没带才退回整批值。
    历史：12:01 `buy Gang jian → east` 把买剑记成了「在集镇小道」。
    """
    n = 0
    for r in (results or []):
        if not isinstance(r, dict):
            continue
        _loc = r.get("loc") or loc
        try:
            if facade.remember_action(
                    r.get("cmd"), ok=bool(r.get("ok")),
                    known=bool(r.get("known", False)),
                    changes=r.get("changes") or {}, raw=r.get("raw") or "",
                    loc=_loc):
                n += 1
        except Exception:
            continue
    return n
