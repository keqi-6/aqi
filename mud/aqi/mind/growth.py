"""成长与生死：只记录游戏明确说的事，不猜。
- 死亡 → 停手、清计划、等复活
- 复活 → 解除
- 学会技能/挣到第一笔钱/完成第一条任务 → 里程碑
"""
import sys, time, re
from aqi.core import runtime

DEATH = ("你死了", "你已死亡", "你已经死亡", "鬼门关", "黑白无常", "你被杀死")
REVIVE = ("你复活了", "你又活了过来", "回到阳间", "还阳")

def death_social_ops(dead):
    if not dead:
        return []
    return [{"op": "feel", "args": {"system": "panic", "delta": 0.15, "why": "死了"}},
            {"op": "affect", "args": {"dv": -0.2, "da": 0.15, "why": "死了"}}]

def _mark(world, key, text):
    m = world.setdefault("milestones", {})
    if key in m: return False
    m[key] = {"text": str(text)[:60], "ts": time.time()}
    return True

def note(out, state=None, world=None, results=None):
    t = str(out or "")
    if world is None: world = {}
    if any(k in t for k in DEATH):
        world["dead"] = True
        world["dead_ts"] = time.time()
        try:
            from aqi.mind import plan as _p, follow as _f
            _p.clear(world); _f.stop(world, "死了")
        except Exception:
            pass
        try:
            if runtime.database_states():
                from aqi.core import presence
                from aqi.game.events import project_social_input
                if not results:
                    raise presence.RunStopped("storage_fault", "death appraisal lacks event references")
                project_social_input(results, "mud.action.death.v1", {"dead": True})
            else:
                from aqi.social import affect
                affect.feel("panic", 0.15, "死了")
                affect.apply(-0.2, 0.15, "死了")
        except Exception:
            pass
        try:
            from aqi.memory import memories
            memories.remember("我死了：" + t[-80:], 0.7)
        except Exception:
            pass
        try:
            import bus
            bus.push("mud", "death", "我死了", type="death", salience=1.0)
        except Exception:
            pass
        return "dead"
    if world.get("dead") and any(k in t for k in REVIVE):
        world["dead"] = False
        try:
            from aqi.memory import memories
            memories.remember("我又活过来了", 0.55)
        except Exception:
            pass
        return "revive"
    if "学会" in t and any(k in t for k in ("技能", "招式", "功夫")):
        _mark(world, "first_skill", t)
    if re.search(r"获得.{0,6}(两|文|铜板|银子)", t) or "第一笔钱" in t:
        _mark(world, "first_money", t)
    return ""

def milestones(world):
    return (world or {}).get("milestones") or {}
