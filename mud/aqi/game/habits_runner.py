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
