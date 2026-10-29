"""阿栖 v4：模型读状态 → 动作 → 模型判断因果 → 学习「动作→效果」技能表。

不再用正则判断成功；所有状态判断与因果推理都交给模型，
程序只负责持久化和检索。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import os as _os, time as _time
_os.environ["TZ"] = "Asia/Shanghai"
try: _time.tzset()
except Exception: pass
import json, os, re, sys, time, datetime
sys.path.insert(0, MUD + "")
from aqi.body import body as gbody
from aqi.memory import actions, skills as skills_module
from aqi.core import loop as cogloop
from aqi.memory import memory_os
from aqi.core.registry import Registry
from aqi.core import runtime
import bus
from aqi.mind import objectives, status as gstatus, worldmap

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
STATE = MUD + "/world.json"; BLOG = "/tmp/brain.log"
from aqi.core import llmcfg
from aqi.core.num import num
from aqi.game.result import judge
def load_commands():
    try:
        return open(MUD + "/commands.txt", encoding="utf-8").read().strip()
    except Exception:
        return ""

COMMANDS = load_commands()

BUDGET = int(os.environ.get("LLM_BUDGET", "60"))
_CALLS = {"n": 0}

def llm(sys, user, temp=0.3, mx=500):
    if _CALLS["n"] >= BUDGET:
        raise RuntimeError("本轮模型调用预算用尽")
    _CALLS["n"] += 1
    return llmcfg.ask_system(sys, user, temp=temp, max_tokens=mx, module="brain")
USAGE_LOG = "/tmp/token_usage.jsonl"

def _log_usage(mod, u):
    try:
        rec = {"t": time.strftime("%m-%d %H:%M"), "mod": mod,
               "in": u.get("prompt_tokens", 0), "out": u.get("completion_tokens", 0),
               "hit": (u.get("prompt_cache_hit_tokens") or 0)}
        with open(USAGE_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass

def jload(p, d):
    if p == STATE: return runtime.load("world", d)
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

def jsave(p, o):
    if p == STATE: return runtime.save("world", o)
    json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def _ts_state(st):
    st = st or {}
    try:
        return max(float(st.get("observed_at") or 0), float(st.get("look_at") or 0),
                   float(st.get("body_at") or 0))
    except Exception:
        return 0.0

def _merge_world(cur, fresh):
    """brain 只写自己这一回合的字段；不整文件覆盖别的写者。

    保留：更新的观测时间/来源、更新的 last_state、last_proactive_ts、
    command_log/help_cache 里更新的条目。
    """
    cur = dict(cur or {})
    out = dict(cur)
    out.update(fresh or {})
    # 观测时间：谁新听谁的
    if float(cur.get("last_observed_at") or 0) > float(out.get("last_observed_at") or 0):
        out["last_observed_at"] = cur.get("last_observed_at")
        if cur.get("last_observation_source"):
            out["last_observation_source"] = cur.get("last_observation_source")
    # 主动发言时间只增不减
    out["last_proactive_ts"] = max(float(cur.get("last_proactive_ts") or 0),
                                   float(out.get("last_proactive_ts") or 0))
    # 状态帧：用观测时间更新的一帧
    if _ts_state(cur.get("last_state")) > _ts_state(out.get("last_state")):
        out["last_state"] = cur.get("last_state")
    # 命令/help 缓存：按各自 at 合并，不丢另一写者的新条目
    for k in ("command_log", "help_cache"):
        merged = dict(out.get(k) or {})
        for name, ent in (cur.get(k) or {}).items():
            old = merged.get(name) or {}
            if float((ent or {}).get("at") or 0) > float((old or {}).get("at") or 0):
                merged[name] = ent
        out[k] = merged
    return out

def _save_world(world):
    merged = runtime.update("world", lambda cur: _merge_world(cur, world))
    world.clear(); world.update(merged or {})
    return merged
def tail(n=2400):
    if not os.path.exists(LOG): return ""
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        s = os.path.getsize(LOG); f.seek(max(0, s - n)); return f.read()
def send(c): open(IN, "a", encoding="utf-8").write(c + "\n")

BODY = gbody.Body()


def send_wait(cmd, timeout=12):
    """发命令并等提示符 '>' 出现，确保拿到完整一帧。"""
    return BODY.act(cmd, timeout)["raw"]

ACT_SYS = """你要先解释、再计划、最后给命令。
输出 JSON：{"explain":"上一轮为什么失败/现在缺什么（一句话）","plan":["命令1","命令2"]}
命令：look / 方向(n s e w) / get <英文名> / fill <容器> / drink <容器> / eat <食物> / ask <人> about <事> / jq
如果给了「学过的经验」，优先照它做。
「这些做法已经失败过」里的命令绝对不要再用，必须换一种做法。
不确定某条命令怎么用时，先 help <命令> 查。
【可用命令（来自游戏源码）】
""" + COMMANDS

def observe(full=None):
    # 兼容入口；规则在 aqi.game.observer.Observer
    from aqi.game.observer import Observer
    return Observer(BODY).observe(full)


class Skills:
    """技能库外观（真实数据在 aqi.memory.skills / store）。"""

    def record(self, action, effect, ok):
        return skills_module.record(action, effect, ok)

    @property
    def d(self):
        return {r["cmd"]: r for r in skills_module._all()}


def read_jq():
    """游戏自己的任务提示（它会把该做的事写在括号里）。"""
    try:
        out = send_wait("jq", timeout=8)
        if any(k in out for k in ("请输入密码", "英文名字", "Input 1 for GBK", "编码已改为")):
            return ""
        keep = []
        for l in out.splitlines():
            t = l.strip()
            if not t or t.startswith((">>>", ">")): continue
            if any(k in t for k in ("【北侠QQ群】", "【闲聊】", "【图片", "【表情", "【动画表情")): continue
            keep.append(t)
        if keep:
            from aqi.mind import hint as _hint
            return _hint.clean("\n".join(keep))
    except Exception:
        pass
    return ""


REG = Registry().load({"store": None})


def _observe_ctx(world, skills):
    st, _ = observe()
    # 上一轮喝/吃没读到新鲜 hp 的，等这一帧再确认；确认不了就继续等/过期。
    try:
        from aqi.game.learning import confirm_pending
        world["confirmed"] = confirm_pending(world, st)
    except Exception:
        world["confirmed"] = []
    if st.get("location") in (None, "", "未知"):
        st["location"] = world.get("last_known_location") or "未知"
    else:
        world["last_known_location"] = st["location"]
    st["status_words"] = gstatus.snapshot(st.get("hp_num") or {})
    try:
        st["untried_exits"] = worldmap.known(worldmap.load(), st.get("location") or "").get("没试过的", [])
    except Exception:
        st["untried_exits"] = []
    REG.ctx.update({"skills": skills})
    REG.dispatch("on_observe", REG.ctx, st, world)
    try:
        hot, chars = [], 0
        for x in memory_os.working(8, world="mud"):
            if chars + len(x["text"]) > 400: break
            hot.append(x["text"]); chars += len(x["text"])
        world["hot_memory"] = hot
    except Exception:
        world["hot_memory"] = []
    return st


def _refresh(st, world):
    """感知之后、决策之前：体检、探索候选、路线、地图、任务提示。"""
    REG.dispatch("on_tick", REG.ctx, world, st)
    try:
        cogloop.run(REG, REG.ctx, st, world)
    except Exception:
        pass
    hp = st.get("hp_num") or {}
    if hp.get("food", 999) > 80 and hp.get("water", 999) > 80 and (world.get("drives") or {}).get("好奇", 0) > 0.7:
        try:
            if len(world.get("log") or []) % 3 == 0:
                t = actions.suggest()
                if t: world["try_cmd"] = t
        except Exception:
            pass
    from aqi.game.refresh import context as _ctx, quest as _quest, social as _social
    try:
        _ctx(st, world)
    except Exception:
        pass
    hint = _quest(st, world, read_jq)
    pending, heard = _social(world)
    return hint, pending, heard
    return hint, pending, heard


def _decide(st, world, skills, drv, pending, hint, heard):
    """有惦记的事就先做；否则由她自己决定这一刻。返回 (ok, what, before, cmds, allout)。"""
    try:
        from aqi.mind import workspace as _ws
        world["workspace"] = _ws.tick(st, world, qq=world.get("heard_qq") or [])
    except Exception:
        world["workspace"] = {}
    # 死亡：不抢操作，只观察等复活
    if world.get("dead"):
        _b, _ = observe(full=True)
        return True, "已死亡，等复活", _b, [], ""
    try:
        from aqi.game.reflexes import run as _run_reflex
        _ref = _run_reflex(st, world, send_wait, observe)
        if _ref is not None:
            return _ref
    except Exception:
        pass
    # P3-B：习惯只作为倾向给同一个 mind，不再在 LLM 前直接执行。
    try:
        from aqi.mind import habits as _hb
        world["habit"] = _hb.best(st, world)
    except Exception:
        world["habit"] = None
    try:
        from aqi.game.context import build as _build_ctx
        pathmem = _build_ctx(st, world)
    except Exception:
        pathmem = ""
    try:
        from aqi.mind import intentions as _I3, behavior as _bh3
        _cur = _I3.current()
        if _cur and not _cur.get("next"):
            _ch = _bh3.lookup(_cur.get("goal", ""), st, world)
            if _ch: _I3.touch(_cur["id"], next_step=_ch[0])
    except Exception:
        pass
    from aqi.game.turn import take as _take_turn
    return _take_turn(st, world, drv, pending, hint, heard, pathmem, send_wait, observe)


def _record(world, st, before, ok, what, cmds, allout, pending, hint):
    """动作之后：记账、学经验、落盘。"""
    _tr = None
    _judged = None
    try:
        _tr = world.pop("turn_results", None)
        if _tr is not None:
            world["last_command_results"] = _tr[-8:]
            try:
                from aqi.game.turn import turn_status
                _stt = turn_status(_tr)
            except Exception:
                from aqi.game.turn import turn_status as _ts
                _stt = _ts(_tr)
            world["turn_ok"] = _stt["turn_ok"]
            world["progress_ok"] = _stt["progress_ok"]
            world["turn_unknown"] = int(_stt.get("unknown", 0))
            try:
                from aqi.game.feedback_learning import learn_results
                world["feedback_learned"] = learn_results(world, _tr,
                    (before or {}).get("location") or (st or {}).get("location") or "")
            except Exception:
                pass
            try:
                from aqi.mind import effects
                for _r in _tr:
                    if _r.get("changes"):
                        effects.observe_delta(_r.get("cmd"), _r["changes"])
            except Exception:
                pass
            ok = _stt["turn_ok"]
        else:
            _res = judge(cmds[0] if cmds else what, st, before, allout)
            _judged = _res
            _known = bool(getattr(_res, "known", True))
            # unknown 不是 failure；只有已知失败才让 turn_ok=False
            ok = bool(getattr(_res, "ok", False) or not _known)
            world["turn_ok"] = bool(ok)
            world["progress_ok"] = bool(getattr(_res, "ok", False))
            world["turn_unknown"] = 0 if _known else 1
        if _tr:
            _pick = next((r for r in _tr if not r.get("ok")), _tr[0])
            world["last_result"] = {"cmd": _pick.get("cmd", ""), "ok": _pick.get("ok"),
                                    "error": _pick.get("error", ""),
                                    "changes": _pick.get("changes", {}),
                                    "raw": (allout or "")[-300:]}
        else:
            world["last_result"] = {"cmd": (cmds[0] if cmds else what), "ok": ok,
                                    "raw": (allout or "")[-300:]}
    except Exception:
        pass
    try:
        from aqi.game.events import remember_results
        _loc = (before or {}).get("location") or (st or {}).get("location") or ""
        _actions = _tr
        if not _actions and _judged:
            _actions = [{"cmd": cmds[0] if cmds else what,
                         "ok": bool(getattr(_judged, "ok", False)),
                         "known": bool(getattr(_judged, "known", False)),
                         "changes": getattr(_judged, "changes", {}) or {},
                         "raw": allout or ""}]
        remember_results(world, _actions or [], _loc)
    except Exception:
        pass
    try:
        from aqi.game.learning import learn_appraisal
        learn_appraisal(world, list(_tr or []), bool(world.get("turn_ok", ok)),
                        bool(world.get("progress_ok", ok)))
    except Exception:
        pass
    if ok and pending:
        for o in objectives.pending():
            if o["text"][:8] in what or what[:8] in o["text"]:
                objectives.close(o["id"], "做完了")
    try:
        if any(str(c).lower() in ("hp", "i", "sc") for c in (cmds or [])):
            world["last_check"] = time.time()
    except Exception:
        pass
    try:
        from aqi.mind import selfstate as _ss
        from aqi.social import qq_mind as _qm
        _ss.tick(world, st, group=_qm.latest_group()); world["self_brief"] = _ss.brief()
    except Exception:
        world["self_brief"] = ""
    try:
        from aqi.mind import inner as _inner
        _inner.mark_action()
    except Exception:
        pass
    try:
        world["recent_cmds"] = (world.get("recent_cmds") or [])[-8:] + list(cmds or [])
    except Exception:
        pass
    try:
        from aqi.game.learning import learn_supply
        world["supply_result"] = learn_supply(world, st, before, cmds, allout)
    except Exception:
        pass
    try:
        from aqi.game.learning import learn_action_effects
        world["learn_result"] = learn_action_effects(world, st, before, ok, cmds, allout,
                                                     progress_ok=world.get("progress_ok", ok))
    except Exception:
        pass
    try:
        from aqi.game.learning import learn_move
        world["move_result"] = learn_move(world, st, before, cmds)
    except Exception:
        pass
    loc = before.get("location") or before.get("room") or ""
    world["last_out"] = (allout or "")[-400:]
    world["last_action_ts"] = time.time()
    try:
        from aqi.game.context_learning import learn_context
        world["context_learned"] = learn_context(world, st, before, ok, what, cmds, allout, loc, REG)
    except Exception:
        pass
    try:
        from aqi.game.progress import record_progress
        world["progress_result"] = record_progress(world, st, before, ok, what, cmds, allout, loc)
    except Exception:
        pass
    try:
        from aqi.game.events import publish_action
        publish_action(world, ok, what, cmds, loc, allout)
    except Exception:
        pass
    if before.get("status_text"):
        world["last_status_text"] = before["status_text"]
    if (world.get("last_state") or {}).get("location") == before.get("location"):
        world["stay_count"] = int(world.get("stay_count", 0)) + 1
    else:
        world["stay_count"] = 0
    world["last_state"] = before
    _obs_at = (before or {}).get("observed_at") or (before or {}).get("look_at")
    if _obs_at:
        world["last_observed_at"] = float(_obs_at)
        world["last_observation_source"] = "aqi.brain"
    hist = world.setdefault("plan_hist", [])
    hist.append(" ".join(cmds) if cmds else what)
    world["plan_hist"] = hist[-4:]
    if len(hist) >= 3 and len(set(hist[-3:])) == 1:
        world["loop_warn"] = "你已经连续三次做同一件事，没有进展；换个地方或者换个办法"
    world["last_plan"] = cmds or [what]
    world["log"] = (world.get("log", []) + [{"t": datetime.datetime.now().strftime("%H:%M"),
                    "task": what, "ok": ok}])[-40:]
    try:
        _save_world(world)
    except Exception as e:
        print("world merge save failed, fallback full save:", e)
        jsave(STATE, world)
    return ok


def main(steps):
    world = jload(STATE, {})
    skills = Skills()
    for i in range(steps):
        if world.get("dead") and time.time() - world.get("dead_ts", 0) < 150:
            time.sleep(60); continue
        if world.get("dead"):
            world["dead"] = False
            bus.push("mud", "revive", "应该已经投胎回来了")
        try:
            world["focal"] = (runtime.load("state", {}) or {}).get("focal") or []
        except Exception:
            world["focal"] = []
        st = _observe_ctx(world, skills)
        drv = world.get("drives") or {}
        try:
            hint, pending, heard = _refresh(st, world)
            ok, what, before, cmds, allout = _decide(st, world, skills, drv, pending, hint, heard)
            ok = _record(world, st, before, ok, what, cmds, allout, pending, hint)
        except RuntimeError as e:
            print("停止：", e); break
        d0 = world.get("drives", {})
        print(f"[{i}] {what[:36]} | ok={ok} unknown={world.get('turn_unknown', 0)} | 需求 {d0}")
        open(BLOG, "a", encoding="utf-8").write(f"{datetime.datetime.now():%H:%M} {what} ok={ok} {d0}\n")
    # 整轮结束后由 LLM 判断值得记住什么（每轮一次，不逐命令写日记）
    try:
        from aqi.memory import judge as _mj
        world["memory_judge"] = _mj.reflect_turn(
            world, world.get("last_command_results") or [],
            (world.get("last_state") or {}).get("location") or "",
            world.get("last_out") or "")
        _save_world(world)
    except Exception:
        world["memory_judge"] = None


if __name__ == "__main__":
    if os.environ.get("AQI_ALLOW_LEGACY_BRAIN") != "1":
        print("legacy brain.py disabled: use aqi2/cli_brain.py (single body)")
        raise SystemExit(2)
    if any(k in tail(220) for k in ("请输入密码", "英文名字", "Input 1 for GBK")):
        print("会话不在游戏内，先 boot")
        raise SystemExit(1)
    main(int(os.environ.get("STEPS", "3")))
