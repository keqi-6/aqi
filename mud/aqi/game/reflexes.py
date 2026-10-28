"""前置反射：跟随、路引、濒死、计划。
命中返回 (ok, what, before, cmds, allout)，否则 None。
"""
import re, time
from aqi.core.num import num
from aqi.game.result import error_of

def follow(st, world, send, observe):
    try:
        from aqi.mind import follow as _fw
        if not _fw.active(world):
            return None
        stop, why = _fw.should_stop(world, world.get("quest") or {})
        if stop:
            _fw.stop(world, why)
            return None
        b, _ = observe(full=True)
        return True, "跟随中：" + str((world.get("follow") or {}).get("target", "")), b, [], ""
    except Exception:
        return None

def guidance(st, world, send, observe):
    try:
        from aqi.mind import guidance as _gd
        if not _gd.active(world):
            return None
        step = _gd.next_step(world)
        ex = set(st.get("exits") or [])
        if not step or (ex and step.get("dir") not in ex):
            _gd.clear(world)
            world.setdefault("notices", []).append("这条路和眼前出口对不上，先停下")
            return False, "指引和出口不符，停下", st, [], ""
        bf, _ = observe(full=True)
        out = send(step["dir"])
        af, _ = observe(full=True)
        v = _gd.verify(world, bf, af, out)
        _gd.note(world, v.get("ok"), v.get("why", ""))
        if v.get("ok"):
            _gd.advance(world)
        else:
            world.setdefault("notices", []).append("路不对：" + (v.get("why") or "")[:40])
        return bool(v.get("ok")), "按指引：" + step["dir"], bf, [step["dir"]], out
    except Exception:
        return None

def survival(st, world, send, observe):
    try:
        hp = st.get("hp_num") or {}
        if num(hp, "water") > 0 and num(hp, "food") > 0:
            return None
        try:
            from aqi.mind import plan as _p
            _p.clear(world)
        except Exception:
            pass
        kw = ""
        try:
            from aqi.mind import info as _info
            kw = _info.known_water() if num(hp, "water") <= 0 else ""
        except Exception:
            pass
        if kw and kw != (st.get("location") or ""):
            try:
                from aqi.mind import route
                seq = route.steps(st.get("location") or "", kw)
                if seq:
                    bf, _ = observe(full=True)
                    out = send(seq[0][0])
                    return True, "渴急了，去" + kw, bf, [seq[0][0]], out
            except Exception:
                pass
        if kw and kw == (st.get("location") or ""):
            try:
                from aqi.body import containers
                lv = str((containers.peek("hulu") or {}).get("level") or "")
                cmd = "drink hulu" if lv not in ("", "空") else "fill hulu"
                bf, _ = observe(full=True)
                out = send(cmd)
                return True, "在水边：" + cmd, bf, [cmd], out
            except Exception:
                pass
        return None
    except Exception:
        return None

def plan(st, world, send, observe):
    try:
        from aqi.mind import plan as _p
        if not _p.active(world):
            return None
        step = _p.next_step(world)
        ex = set(st.get("exits") or [])
        hp = st.get("hp_num") or {}
        age = time.time() - float((world.get("plan") or {}).get("ts") or 0)
        bad = ((not step) or (ex and step not in ex) or num(hp, "water") < 35
               or num(hp, "food") < 35 or age > 1200)
        if bad:
            _p.clear(world)
            return None
        goal = (world.get("plan") or {}).get("goal", "")
        all_steps = list((world.get("plan") or {}).get("steps") or [])
        out = send(step[:40])
        if error_of(out):
            _p.clear(world)
            world.setdefault("notices", []).append("计划这一步没走通，停下重想")
            b, _ = observe(full=True)
            return False, "计划这一步失败，停下", b, [step], out
        _p.advance(world)
        if not _p.active(world):
            try:
                from aqi.mind import behavior, intentions
                behavior.record(goal, all_steps, ok=not error_of(out), state=st, world=world)
                for it in intentions.all():
                    if it.get("status") == "active" and (goal[:4] in it.get("goal", "") or it.get("goal", "")[:4] in goal):
                        intentions.touch(it["id"], progress=min(0.9, float(it.get("progress", 0)) + 0.4),
                                          note="按计划到了")
                        break
            except Exception:
                pass
        b, _ = observe(full=True)
        return True, f"按计划（{goal[:14]}）：{step}", b, [step], out
    except Exception:
        return None

def run(st, world, send, observe):
    for fn in (follow, guidance, survival, plan):
        r = fn(st, world, send, observe)
        if r is not None:
            return r
    return None
