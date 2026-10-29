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
            world.setdefault("notices", []).append("这条路和眼前出口对不上，先放下")
            # 交回 LLM：不替她“停下”，也不让一条失效指引吃掉整轮决策
            return None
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

def plan(st, world, send, observe):
    try:
        from aqi.mind import plan as _p
        if not _p.active(world):
            return None
        if (world.get("plan") or {}).get("source") != "mind":
            # 旧程序 plan 不再执行；只执行心智承诺的计划
            _p.clear(world)
            return None
        if not _p.valid(world, st.get("location") or ""):
            _p.clear(world)
            return None
        step = _p.next_step(world)
        ex = set(st.get("exits") or [])
        hp = st.get("hp_num") or {}
        age = time.time() - float((world.get("plan") or {}).get("ts") or 0)
        from aqi.world import map as _wm
        _usable = bool(step and " " in str(step) and
                       _wm.step_usable(_wm.load(), st.get("location") or "", step))
        bad = ((not step) or (ex and step not in ex and not _usable) or age > 1200)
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
        b, _ = observe(full=True)
        _p.advance(world, (b or {}).get("location") or st.get("location") or "")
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
        return True, f"按计划（{goal[:14]}）：{step}", b, [step], out
    except Exception:
        return None

def run(st, world, send, observe):
    for fn in (follow, guidance, plan):
        r = fn(st, world, send, observe)
        if r is not None:
            return r
    return None
