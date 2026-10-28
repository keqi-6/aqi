"""习惯/整备快路径：线索足够强就直接做，不进入慢思考。"""
import re

def fast(st, world, send, observe):
    try:
        from aqi.mind import habits
        h = habits.best(st, world)
        if h and habits.allow(h.get("cmd"), st):
            bf, _ = observe(full=True)
            out = send(h["cmd"][:40])
            af, _ = observe(full=True)
            habits.note_result(h["cmd"], bf, af)
            ok = not bool(re.search(r"什么？|你不能|没有这样|没有这个|听不懂", out or ""))
            return ok, "习惯：" + h["cmd"], bf, [h["cmd"]], out
    except Exception:
        pass
    return None

def slow(st, world, send, observe):
    try:
        from aqi.mind import habits
        from aqi.core.num import num
        h = habits.best(st, world)
        world["habit"] = h
        hp = st.get("hp_num") or {}
        if (h and not world.get("plan") and min(num(hp, "water"), num(hp, "food")) > 35
                and habits.allow(h["cmd"], st)):
            out = send(h["cmd"][:40])
            b, _ = observe(full=True)
            habits.note_result(h["cmd"], st, b)
            return True, f"习惯：{h['cmd']}（{h['strength']}）", b, [h["cmd"]], out
    except Exception:
        world["habit"] = None
    return None

def supply(st, world, send, observe, routine_fn):
    try:
        from aqi.mind import readiness
        r = readiness.state(st)
        loc = st.get("location") or ""
        w_need = (r.get("water") is not None and r["water"] < 0.95)
        f_need = (r.get("food") is not None and r["food"] < 0.95)
        cool = __import__("time").time() - float(world.get("supply_cooldown") or 0) < 600
        at_w = world.get("water_here") == loc and w_need and not cool
        at_f = world.get("food_here") == loc and f_need and not cool
        if not r.get("ready") and (at_w or at_f):
            routine = routine_fn(st, world)
            if routine:
                world["habit_supply"] = True
                out = ""
                for c in routine:
                    out += send(c[:40])
                before, _ = observe(full=True)
                ok = not re.search(r"什么？|你不能|没有这样", out)
                return ok, "整备 → " + " → ".join(routine), before, routine, out
    except Exception:
        pass
    return None
