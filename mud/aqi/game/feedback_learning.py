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
        # M15/P0-1：water 的单一写者是 learning.learn_supply。这里不再
        # 处理 fill：旧实现会在失败时 forget 整条事实，把「溪水 + 证据」误杀
        # （raw 104314，酒铺 fill 失败 → facts 8432 invalid）。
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
