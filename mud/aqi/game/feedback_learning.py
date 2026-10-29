"""从逐条命令回显学习房间能力/睡眠事实；不推断源码规则。"""
import time

def learn_results(world, results, loc):
    if not loc:
        return {}
    from aqi.world import places
    out = {}
    for r in (results or []):
        cmd = str(r.get("cmd") or "").lower()
        raw = str(r.get("raw") or "")
        if cmd.startswith("fill"):
            if "没有地方可以装水" in raw:
                places.clear_here(world, "water")
                places.forget("water", loc)
                places.mark_denied("water", loc, why="fill: 这里没有地方可以装水")
                world["supply_cooldown"] = time.time()
                out["fill"] = "not_water"
            elif "装满清水" in raw or "灌满" in raw:
                places.set_here(world, "water", loc)
                places.learn("water", loc, source="confirmed", conf=1.0)
                out["fill"] = "water"
        if cmd.startswith("sleep"):
            if "一觉醒来" in raw:
                places.set_here(world, "sleep", loc)
                places.learn("sleep", loc, source="observed")
                out["sleep"] = "ok"
            elif "不是你能睡的地方" in raw:
                places.clear_here(world, "sleep")
                places.forget("sleep", loc)
                out["sleep"] = "not_allowed"
            elif "三分钟内睡过" in raw:
                world["sleep_cooldown_until"] = time.time() + 180
                out["sleep"] = "cooldown"
    return out
