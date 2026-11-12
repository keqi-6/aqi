"""阿栖 v4：模型读状态 → 动作 → 模型判断因果 → 学习「动作→效果」技能表。

不再用正则判断成功；所有状态判断与因果推理都交给模型，
程序只负责持久化和检索。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD, rt, resource, MUD_LOG, TOKEN_USAGE, INSTANCE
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
from aqi.core import runtime, presence
import bus
from aqi.mind import objectives, status as gstatus, worldmap

LOG = MUD_LOG
IN = resource("AQI_MUD_IN", "mud_in.txt", "/tmp/mud_in.txt")
STATE = rt("world.json")
BLOG = resource("AQI_BRAIN_LOG", "brain.log", "/tmp/brain.log")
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
        if presence.active():
            raise presence.RunStopped("call_limit")
        raise RuntimeError("本轮模型调用预算用尽")
    _CALLS["n"] += 1
    return llmcfg.ask_system(sys, user, temp=temp, max_tokens=mx, module="brain")
USAGE_LOG = TOKEN_USAGE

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

    保留：更新的观测时间/来源、更新的 last_state、
    command_log/help_cache 里更新的条目。
    """
    cur = dict(cur or {})
    out = dict(cur)
    out.update(fresh or {})
    # 这些字段由brain独占；缺失表示已清理，不能从上次快照复活。
    for key in ("quest_record_pending", "quest_report", "quest_report_action", "quest_report_ts", "jq_receipt"):
        if key not in (fresh or {}):
            out.pop(key, None)
    # 观测时间：谁新听谁的
    if float(cur.get("last_observed_at") or 0) > float(out.get("last_observed_at") or 0):
        out["last_observed_at"] = cur.get("last_observed_at")
        if cur.get("last_observation_source"):
            out["last_observation_source"] = cur.get("last_observation_source")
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


def read_jq(with_receipt=False):
    """默认仍返回展示文字；主循环另取已提交回执的紧凑引用。"""
    try:
        out = send_wait("jq", timeout=8)
    except Exception:
        return {"hint": ""} if with_receipt else ""
    # 完整可用回执先于展示过滤落库；存储故障不可伪装成“没有任务”。
    from aqi.game.events import remember_task_receipt
    receipt = {"raw": out}
    remember_task_receipt(receipt)
    hint = ""
    try:
        from aqi.mind import hint as _hint
        hint = _hint.query_text(out)
    except Exception:
        pass
    if with_receipt:
        return dict({k: receipt[k] for k in ("event_id", "memory_id", "received_at") if k in receipt},
                    hint=hint)
    return hint


REG = Registry().load({"store": None})


def _observe_ctx(world, skills):
    st, _ = observe()
    from aqi.game.events import remember_observation
    remember_observation(st)
    if presence.active() and world.get("needs_reconcile") and not st.get("look_ok"):
        # Observer may fill a missing room from history; that is not a fresh reconciliation.
        raise presence.RunStopped("observation_fault", "fresh room observation required")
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
    from aqi.game.refresh import context as _ctx, quest as _quest, social as _social
    try:
        _ctx(st, world)
    except Exception:
        pass
    hint = _quest(st, world, lambda: read_jq(with_receipt=True))
    pending, heard = _social(world)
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


@presence.finish_call
def _record(world, st, before, ok, what, cmds, allout, pending, hint):
    """动作之后：记账、学经验、落盘。"""
    _tr = None
    _judged = None
    try:
        _tr = world.pop("turn_results", None)
        if _tr is None:
            _judged = judge(cmds[0] if cmds else what, st, before, allout)
    except Exception:
        pass
    from aqi.game.result import learning_results
    from aqi.game.turn import turn_status
    _loc = (before or {}).get("location") or (st or {}).get("location") or ""
    _actions = _tr
    if _actions is None and _judged:
        _actions = [{"cmd": cmds[0] if cmds else what,
                     "ok": bool(getattr(_judged, "ok", False)),
                     "known": bool(getattr(_judged, "known", False)),
                     "changes": getattr(_judged, "changes", {}) or {},
                     "raw": allout or "", "loc": _loc}]
    # AQI-LIFE-20261102：缺结果也显式传 []，不回退为“整轮 ok 就成功”。
    _actions = learning_results(cmds, _actions if _actions is not None else [])
    # 说话回显是动作来源，不是房间/死亡/奖励事实；原文仍随逐命令记录完整保存。
    _speech_only = bool(_actions) and all(
        str(r.get("cmd") or "").strip().lower().split()[:1] == ["say"] for r in _actions)
    _learning_out = "" if _speech_only else allout
    _status = turn_status(_actions)
    ok = _status["turn_ok"]
    _complete = bool(_actions) and all(r["known"] and r["ok"] for r in _actions)
    world.update(turn_ok=ok, progress_ok=_status["progress_ok"],
                 turn_unknown=_status["unknown"],
                 last_command_results=_actions[-8:])
    if _actions:
        _pick = next((r for r in _actions if not r["ok"]), _actions[0])
        world["last_result"] = dict(_pick)
    else:
        world["last_result"] = {"cmd": what, "ok": False, "known": False, "raw": allout or ""}
    try:
        if runtime.database_states():
            from aqi.game.events import remember_social_action
            remember_social_action(world, st, before, what, cmds, _learning_out, _loc, REG, _actions)
        else:
            from aqi.game.events import remember_results
            remember_results(world, _actions, _loc)
    except Exception:
        pass
    # 新实例必须先持久化来源和社会消费输入，再进行可能改变目标的学习。
    if _tr is not None:
        try:
            from aqi.game.feedback_learning import learn_results
            world["feedback_learned"] = learn_results(world, _tr, _loc)
        except Exception:
            pass
        try:
            from aqi.mind import effects
            for _r in _tr:
                if _r.get("changes"):
                    effects.observe_delta(_r.get("cmd"), _r["changes"])
        except Exception:
            pass
    try:
        from aqi.game.learning import learn_appraisal
        if _actions:
            learn_appraisal(world, _actions, ok, _status["progress_ok"])
    except Exception:
        pass
    if _complete and pending:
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
        # M15/P0-3：投影必须用**步后**状态；用 st（步前）会让她在 QQ 里
        # 说“在缓坡”，身体其实已经走到未明谷。
        _ss.tick(world, before or st, group=_qm.latest_group()); world["self_brief"] = _ss.brief()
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
        # M15/P0-2：turn_results 在 :261 已 pop 成 _tr；这里不能再读 world。
        world["supply_result"] = learn_supply(world, st, before, cmds, _learning_out,
                                              results=(_tr or []))
    except Exception:
        pass
    try:
        from aqi.game.learning import learn_action_effects
        world["learn_result"] = learn_action_effects(world, st, before, ok, cmds, _learning_out,
                                                     progress_ok=world.get("progress_ok", ok),
                                                     results=_actions)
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
        world["context_learned"] = learn_context(world, st, before, ok, what, cmds, _learning_out, loc, REG,
                                                 results=_actions)
    except Exception:
        pass
    try:
        from aqi.game.progress import record_progress
        world["progress_result"] = record_progress(world, st, before, ok, what, cmds, _learning_out, loc,
                                                    results=_actions)
    except Exception:
        pass
    try:
        from aqi.game.events import publish_action
        publish_action(world, ok, what, cmds, loc, allout, results=_actions)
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
                    "task": what, "ok": _complete,
                    "known": bool(_actions) and not _status["unknown"]}])[-40:]
    try:
        if presence.active():
            presence.checkpoint()
        else:
            _save_world(world)
    except Exception as e:
        print("world merge save failed, fallback full save:", e)
        jsave(STATE, world)
    return ok


def _run_loop(steps, world):
    skills = Skills()
    for i in range(steps):
        presence.boundary()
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
        if presence.active():
            world["needs_reconcile"] = False
            world["last_state"] = st
            presence.checkpoint()
        drv = world.get("drives") or {}
        try:
            hint, pending, heard = _refresh(st, world)
            ok, what, before, cmds, allout = _decide(st, world, skills, drv, pending, hint, heard)
            ok = _record(world, st, before, ok, what, cmds, allout, pending, hint)
        except RuntimeError as e:
            if presence.active():
                raise presence.RunStopped("brain_fault", type(e).__name__) from e
            print("停止：", e); break
        d0 = world.get("drives", {})
        print(f"[{i}] {what[:36]} | ok={ok} unknown={world.get('turn_unknown', 0)} | 需求 {d0}")
        open(BLOG, "a", encoding="utf-8").write(f"{datetime.datetime.now():%H:%M} {what} ok={ok} {d0}\n")
    # 整轮结束后由 LLM 判断值得记住什么（每轮一次，不逐命令写日记）
    presence.boundary()
    try:
        from aqi.memory import judge as _mj
        world["memory_judge"] = _mj.reflect_turn(
            world, world.get("last_command_results") or [],
            (world.get("last_state") or {}).get("location") or "",
            world.get("last_out") or "")
        _save_world(world)
    except Exception:
        world["memory_judge"] = None


def main(steps):
    if not INSTANCE:
        return _run_loop(steps, jload(STATE, {}))
    try:
        world = runtime.load("world", {}, strict=True)
        if not isinstance(world, dict):
            raise ValueError("invalid world")
    except Exception as e:
        raise presence.RunStopped("storage_fault", type(e).__name__) from e
    from aqi.mind import plan
    with presence.run_scope(world, lambda: _save_world(world)):
        try:
            # 先补提交已存的固定输入，再恢复状态；不重跑_record、不触发网络/模型。
            from aqi.game.events import replay_social, resume_social_record, resume_task_record
            resume_social_record(world)
            replay_social()
            resume_task_record(world)
            # Never replay an interrupted short plan or learning pass on restart.
            if world.get("transport_pending") or world.get("turn_results"):
                world["interrupted_activity"] = {
                    "transport": world.get("transport_pending"),
                    "results": world.get("turn_results") or world.get("last_command_results")}
            plan.clear(world)
            world.update(turn_results=None, transport_pending=None, needs_reconcile=True)
            presence.checkpoint()
            _run_loop(steps, world)
            presence.checkpoint()
        except BaseException as error:
            if isinstance(error, presence.RunStopped):
                stopped = error
            else:
                stopped = presence.RunStopped(
                    "interrupted" if isinstance(error, KeyboardInterrupt) else "brain_fault",
                    type(error).__name__)
            plan.clear(world)
            world["needs_reconcile"] = True
            try:
                presence.checkpoint()
                stopped.saved = True
            except presence.RunStopped as save_error:
                stopped.save_error = save_error.reason
            if stopped is error:
                raise
            raise stopped from error


if __name__ == "__main__":
    if os.environ.get("AQI_ALLOW_LEGACY_BRAIN") != "1":
        print("legacy brain.py disabled: use aqi2/cli_brain.py (single body)")
        raise SystemExit(2)
    if any(k in tail(220) for k in ("请输入密码", "英文名字", "Input 1 for GBK")):
        print("会话不在游戏内，先 boot")
        raise SystemExit(1)
    main(int(os.environ.get("STEPS", "3")))
