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
from aqi.body import canon
from aqi.body import parse as gparse, body as gbody
from aqi.social import affect
from aqi.mind import wm, route, predict
from aqi.memory import actions, skills as skills_module
from aqi.core import loop as cogloop
from aqi.memory import memory_os
from aqi.core.registry import Registry
from aqi.core import runtime
import bus
from aqi.memory import knowledge, memories
from aqi.mind import attention, objectives, status as gstatus, mind, worldmap

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
STATE = MUD + "/world.json"; BLOG = "/tmp/brain.log"
from aqi.core import llmcfg
from aqi.core.num import num
from aqi.game.result import judge, error_of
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
    """观察走 body 接口：raw 全保留，parsed 是视图；缺字段才回退上次。"""
    st = BODY.snapshot(full)
    prev = runtime.load("world", {}).get("last_state", {}) or {}
    _prev_loc = prev.get("location") or ""
    _look_ok = bool(st.get("look_ok"))
    for k in ("exits", "items", "npcs", "status_text"):
        if not st.get(k):
            # look 成功时，空就是空；只有解析失败才回填旧值
            if k == "status_text" or not _look_ok:
                st[k] = prev.get(k)
            else:
                st[k] = []
    if not st.get("location"):
        st["location"] = _prev_loc or runtime.load("world", {}).get("last_known_location") or "未知"
    # 背包跨房间保留
    if not st.get("inventory"):
        st["inventory"] = prev.get("inventory") or []
    if not st.get("location"):
        st["location"] = runtime.load("world", {}).get("last_known_location") or "未知"
    st["hp_num"] = st.get("hp_num") or (prev.get("hp_num") or {})
    st["inventory_count"] = len(st.get("inventory") or [])
    return st, st.get("raw", "")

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
    try:
        aim_id = (world.get("aims") or [{}])[0].get("id", "")
        loc = st.get("location") or ""
        if aim_id == "water":
            d1 = route.describe_steps(loc, "未明谷")
            if d1:
                world["route"] = d1 + "（溪边 fill）"
            else:
                d2 = route.describe_steps(loc, "缓坡")
                world["route"] = (d2 + "，到了再 climb down 进谷找溪水") if d2 else ""
        elif aim_id == "food":
            room, dirs = route.toward_room(loc, want_items=("ye guo", "guo"))
            world["route"] = f"往{room}走：{' → '.join(dirs[:4])}" if dirs else ""
        else:
            world["route"] = ""
    except Exception:
        world["route"] = ""
    try:
        m = worldmap.load()
        m = worldmap.see_room(m, st.get("location"), "", st.get("exits"), st.get("room_items"), st.get("npcs"))
        worldmap.save(m)
    except Exception:
        pass
    try:
        _hp2 = st.get("hp_num") or {}
        _sw = st.get("status_words") or st.get("status_text") or ""
        _av = 1.0
        if num(_hp2, "food") < 25 or num(_hp2, "water") < 25: _av = 0.7
        if any(w in _sw for w in ("战斗", "昏迷", "不能动", "重伤")): _av = 0.45
        world["chat_availability"] = _av
    except Exception:
        world["chat_availability"] = 1.0
    try:
        from aqi.body import containers as _ct
        world["water_left"] = _ct.describe() if _ct.best()[1] else ""
    except Exception:
        world["water_left"] = ""
    try:
        from aqi.mind import selfstate as _ss
        _ss.tick(world, st); world["self_brief"] = _ss.brief()
    except Exception:
        world["self_brief"] = ""
    try:
        from aqi.mind import inner as _inner
        world["inner_thoughts"] = _inner.recent(3)
    except Exception:
        world["inner_thoughts"] = []
    try:
        from aqi.mind import navigation as _nav
        world["nav"] = _nav.advise(st, world)
        world["nav_text"] = _nav.describe(world["nav"])
        # 需求 → 项目：需要去哪儿，就挂一个意图（可以被打断、会淡忘）
        _adv = world["nav"]
        if _adv and (_adv.get("options") or []):
            from aqi.mind import intentions as _I
            _o = _adv["options"][0]
            _goal = {"sleep": "去睡一觉", "water": "去补水", "food": "去找吃的", "shop": "去镇上找活"}[_adv["need"]]
            _goal = _goal + "（" + _o["room"] + "）"
            _existed = any(_goal == i.get("goal") for i in _I.all() if i.get("status") == "active")
            if not _existed:
                _I.add(_goal, why=world["nav_text"], next_step=_o.get("first", ""))

    except Exception:
        world["nav"] = None; world["nav_text"] = ""
    try:
        from aqi.mind import mapview as _mv
        world["mental_map"] = _mv.brief(st) if world.get("nav") else ""
    except Exception:
        world["mental_map"] = ""
    try:
        from aqi.mind import frontier as _fr
        world["agenda"] = _fr.agenda()
    except Exception:
        world["agenda"] = {}
    try:
        from aqi.memory import recipes as _recipes
        world["recipe_index"] = _recipes.index(6)
        _q = " ".join([st.get("location") or ""] + [a.get("aim", "") for a in (world.get("aims") or [])])
        world["recipe_steps"] = _recipes.steps_for(_q, 2, st, world)
        _m = _recipes.match_steps(_q, 1, st, world)
        world["recipe_match"] = _m[0] if _m else []
    except Exception:
        world["recipe_index"] = ""; world["recipe_steps"] = []
    try:
        from aqi.mind import automations as _auto
        _auto.push(world, _auto.check(st, world))
    except Exception:
        pass
    try:
        from aqi.memory import index as _idx
        world["memory_index"] = _idx.block(8)
    except Exception:
        world["memory_index"] = ""
    try:
        from aqi.mind import autonomy
        world["opportunities"] = autonomy.opportunities(st, world)
    except Exception:
        world["opportunities"] = []
    _jq_age = time.time() - float(world.get("jq_ts") or 0)
    if _jq_age > 600 or not world.get("jq_hint"):
        hint = read_jq()
        if hint:
            world["jq_hint"] = hint; world["jq_ts"] = time.time()
        try:
            from aqi.mind import quest as _quest
            _q = None
            try:
                from aqi.mind import understand as _und
                _u = _und.parse("jq", hint, st, world)
                if _u and (_u.get("has_task") is not None):
                    _q = {"has_task": bool(_u.get("has_task")), "finished": bool(_u.get("finished")),
                          "name": _u.get("target") or "", "kind": "", "remaining": "",
                          "raw": hint, "action": _u.get("action") or "",
                          "topics": _quest.ask_topics(hint),
                          "goal": _u.get("goal") or "", "tags": _u.get("tags") or [], "lines": [hint]}
            except Exception:
                _q = None
            if not _q:
                _q = _quest.parse(hint)
            _prev = world.get("quest") or {}
            try:
                from aqi.mind import questflow as _qf
                if _prev.get("action") and _q.get("action") and not _qf.same(_prev.get("action"), _q.get("action")):
                    _qf.clear(world)
            except Exception:
                pass
            if _quest.completed(_prev, _q):
                try:
                    from aqi.mind import questflow as _qf0, jqexp as _jx0
                    _qf0.clear(world); _jx0.on_done()
                except Exception:
                    pass
                world["quest_done"] = int(world.get("quest_done") or 0) + 1
                world.setdefault("notices", []).append(f"任务做完了：{_q.get('name')}，可以回去复命")
                try:
                    from aqi.social import affect as _af
                    _af.feel("play", 0.08, "任务做完了"); _af.feel("seeking", 0.05, "任务做完了")
                except Exception: pass
                try:
                    memories.remember(f"完成了一次任务：{_q.get('name')}", 0.75)
                except Exception: pass
                bus.push("mud", "quest_done", _q.get("name", ""), type="task", salience=0.8)
            world["quest"] = _q
            try:
                _act = str(_q.get("action") or "")
                if _act.lower().startswith("ask ") and " about " in _act:
                    _tgt = _act[4:].split(" about ", 1)[0].strip()
                    if _tgt not in (st.get("npcs") or []) and not (world.get("npc_places") or {}).get(_tgt):
                        from aqi.mind import info as _info_q
                        _info_q.want("npc:" + _tgt, "找到" + _tgt, _tgt + "在哪")
            except Exception:
                pass
        except Exception:
            pass
    else:
        hint = world.get("jq_hint") or ""
    if hint:
        knowledge.add("当前任务", hint, "jq")
    pending = ([{"id": 0, "text": hint, "status": "todo"}] if hint else []) + objectives.pending()
    world["objectives_pending"] = bool(pending)
    heard = " / ".join((m.get("text") or "")[:40] for m in bus.unread_qq(900)[-3:])
    try:
        world["heard_qq"] = [m.get("text", "")[:60] for m in bus.unread_qq(1800)[-2:]]
    except Exception:
        world["heard_qq"] = []
    return hint, pending, heard


def _supply_routine(st, world):
    """在补给点又没满：这是游侠的执拗——一次补到满再走。"""
    hp = (st.get("hp_num") or {})
    inv = [str(x) for x in (st.get("inventory") or [])]
    items = [str(x) for x in (st.get("room_items") or [])]
    try:
        from aqi.body import containers as _ct
        left, cname, level = _ct.best()
    except Exception:
        left, cname, level = 0, "", ""
    cmds = []
    water = hp.get("water") or 0
    food = hp.get("food") or 0
    wmax = hp.get("max_water") or 300
    fmax = hp.get("max_food") or 300
    if water < wmax * 0.9:
        if cname and left:
            cmds += [f"drink {cname}"] * min(4, max(1, int((wmax * 0.9 - water) / 40)))
        elif any("Hulu" in x for x in inv):
            cmds += ["fill hulu", "drink hulu", "drink hulu"]
    if food < fmax * 0.9:
        if any("ye guo" in x.lower() for x in inv): cmds += ["eat ye guo", "eat ye guo"]
        elif any("ye guo" in x.lower() for x in items): cmds += ["get ye guo", "eat ye guo"]
    return cmds[:5]

def _decide(st, world, skills, drv, pending, hint, heard):
    """有惦记的事就先做；否则由她自己决定这一刻。返回 (ok, what, before, cmds, allout)。"""
    try:
        from aqi.mind import workspace as _ws
        world["workspace"] = _ws.tick(st, world, qq=[])
    except Exception:
        world["workspace"] = {}
    # 死亡：不抢操作，只观察等复活
    if world.get("dead"):
        _b, _ = observe(full=True)
        return True, "已死亡，等复活", _b, [], ""
    # 持续动作：跟随中
    try:
        from aqi.mind import follow as _fw
        if _fw.active(world):
            _stop, _why = _fw.should_stop(world, world.get("quest") or {})
            if _stop:
                _fw.stop(world, _why)
            else:
                _b, _ = observe(full=True)
                return True, "跟随中：" + str((world.get("follow") or {}).get("target", "")), _b, [], ""
    except Exception:
        pass
    # 临时路线：别人口述的指引，走一步核一步，不盲信
    try:
        from aqi.mind import guidance as _gd
        if _gd.active(world):
            _stp = _gd.next_step(world)
            _ex = set(st.get("exits") or [])
            if not _stp or (_ex and _stp.get("dir") not in _ex):
                _gd.clear(world); world.setdefault("notices", []).append("这条路和眼前出口对不上，先停下")
                return False, "指引和出口不符，停下", st, [], ""
            _bf, _ = observe(full=True)
            _o = send_wait(_stp["dir"])
            _af, _ = observe(full=True)
            _v = _gd.verify(world, _bf, _af, _o)
            _gd.note(world, _v.get("ok"), _v.get("why", ""))
            if _v.get("ok"): _gd.advance(world)
            else: world.setdefault("notices", []).append("路不对：" + (_v.get("why") or "")[:40])
            return bool(_v.get("ok")), "按指引：" + _stp["dir"], _bf, [_stp["dir"]], _o
    except Exception:
        pass
    # 生理见底：先中断计划，去已知水源/找水；这不是任务脚本，是活命
    try:
        _hpc = st.get("hp_num") or {}
        if num(_hpc, "water") <= 0 or num(_hpc, "food") <= 0:
            try:
                from aqi.mind import plan as _pc0
                _pc0.clear(world)
            except Exception:
                pass
            _kw = ""
            try:
                from aqi.mind import info as _ic0
                _kw = _ic0.known_water() if num(_hpc, "water") <= 0 else ""
            except Exception:
                pass
            if _kw and _kw != (st.get("location") or ""):
                try:
                    from aqi.mind import route as _rc0
                    _seq = _rc0.steps(st.get("location") or "", _kw)
                    if _seq:
                        _bf, _ = observe(full=True)
                        _o = send_wait(_seq[0][0])
                        return True, "渴急了，去" + _kw, _bf, [_seq[0][0]], _o
                except Exception:
                    pass
            if _kw and _kw == (st.get("location") or ""):
                try:
                    from aqi.body import containers as _ctc
                    _hv = str((_ctc.peek("hulu") or {}).get("level") or "")
                    _cmd = "drink hulu" if _hv not in ("", "空") else "fill hulu"
                    _bf, _ = observe(full=True)
                    _o = send_wait(_cmd)
                    return True, "在水边：" + _cmd, _bf, [_cmd], _o
                except Exception:
                    pass
            # 没有已知水源/可执行动作时，不在这里 return，交给后面的问人/探索候选
    except Exception:
        pass
    # 计划执行：路线已定，就自然走完；只在路断/濒死时退出
    try:
        from aqi.mind import plan as _plan
        if _plan.active(world):
            _stp = _plan.next_step(world)
            _ex = set(st.get("exits") or [])
            _hp = st.get("hp_num") or {}
            _age = time.time() - float((world.get("plan") or {}).get("ts") or 0)
            _bad = ((not _stp) or (_ex and _stp not in _ex) or (num(_hp, "water") < 35)
                    or (num(_hp, "food") < 35) or _age > 1200)
            if _bad:
                _plan.clear(world)
            else:
                _goal = (world.get("plan") or {}).get("goal", "")
                _all_steps = list((world.get("plan") or {}).get("steps") or [])
                _o = send_wait(_stp[:40])
                if error_of(_o):
                    _plan.clear(world)
                    world.setdefault("notices", []).append("计划这一步没走通，停下重想")
                    _b, _ = observe(full=True)
                    return False, "计划这一步失败，停下", _b, [_stp], _o
                _plan.advance(world)
                if not _plan.active(world):
                    try:
                        from aqi.mind import behavior as _bh, intentions as _I4
                        _bh.record(_goal, _all_steps, ok=not re.search(r"什么？|你不能|没有这样", _o or ""), state=st, world=world)
                        for _it in _I4.all():
                            if _it.get("status") == "active" and (_goal[:4] in _it.get("goal", "") or _it.get("goal", "")[:4] in _goal):
                                _I4.touch(_it["id"], progress=min(0.9, float(_it.get("progress", 0)) + 0.4),
                                          note="按计划到了")
                                break
                    except Exception:
                        pass
                _b, _ = observe(full=True)
                return True, f"按计划（{_goal[:14]}）：{_stp}", _b, [_stp], _o
    except Exception:
        pass
    # 快路径：熟练习惯先做，命中就不进入慢思考
    try:
        from aqi.mind import habits as _hb
        _h = _hb.best(st, world)
        if _h and _hb.allow(_h.get("cmd"), st):
            _bf, _ = observe(full=True)
            _o = send_wait(_h["cmd"][:40])
            _af, _ = observe(full=True)
            _hb.note_result(_h["cmd"], _bf, _af)
            _ok = not bool(re.search(r"什么？|你不能|没有这样|没有这个|听不懂", _o or ""))
            return _ok, "习惯：" + _h["cmd"], _bf, [_h["cmd"]], _o
    except Exception:
        pass
    try:
        pathmem = worldmap.summary(worldmap.load(), st.get("location") or "")
    except Exception:
        pathmem = ""
    try:
        _b = (world.get("workspace") or {}).get("broadcast") or []
        world["attention"] = [{"想": x.get("text", ""), "权重": round(float(x.get("score") or 0), 2)} for x in _b[:4]]
    except Exception:
        world["attention"] = []
    try:
        hp = st.get("hp_num") or {}
        need = []
        if num(hp, "water") < 30: need.append("装水 水源 河边 溪水")
        if num(hp, "food") < 30: need.append("找吃的 野果 食物")
        if (world.get("drives") or {}).get("困", 0) > 0.8: need.append("睡觉 客栈 厢房")
        q = " ".join([st.get("location") or "", world.get("body_blocked") or ""] + need + ["商店 出门"])
        world["kb_hints"] = [k["text"][:80] for k in knowledge.search(q)[:3]]
    except Exception:
        world["kb_hints"] = []
    try:
        cands = []
        aims = world.get("aims") or []
        if aims: cands.append({"kind": "aim", "text": "最要紧：" + aims[0]["aim"]})
        if world.get("jq_hint"): cands.append({"kind": "quest", "text": "任务提示：" + world["jq_hint"][:80], "rel": 0.9})
        if world.get("last_out"): cands.append({"kind": "recent", "text": "刚发生：" + world["last_out"][-160:], "ts": time.time()})
        cands.append({"kind": "affect", "text": "心情：" + affect.tone()})
        for k in (world.get("kb_hints") or [])[:3]:
            cands.append({"kind": "knowledge", "text": str(k)[:80], "rel": 0.7})
        try:
            for m in memories.recall(" ".join([st.get("location") or "", (aims[0]["aim"] if aims else "")]), k=3):
                cands.append({"kind": "memory", "text": m["text"][:60], "ts": m.get("ts")})
        except Exception:
            pass
        world["wm"] = wm.assemble(cands)
    except Exception:
        world["wm"] = []

    try:
        from aqi.mind import intentions as _I3, behavior as _bh3
        _cur = _I3.current()
        if _cur and not _cur.get("next"):
            _ch = _bh3.lookup(_cur.get("goal", ""), st, world)
            if _ch: _I3.touch(_cur["id"], next_step=_ch[0])
    except Exception:
        pass
    # 习惯（系统1）：线索足够强，直接做，不进入深思
    try:
        from aqi.mind import habits as _hb
        _h = _hb.best(st, world)
        world["habit"] = _h
        _hp9 = st.get("hp_num") or {}
        if (_h and not world.get("plan") and min(num(_hp9, "water"), num(_hp9, "food")) > 35
                and _hb.allow(_h["cmd"], st)):
            _o = send_wait(_h["cmd"][:40])
            _b, _ = observe(full=True)
            _hb.note_result(_h["cmd"], st, _b)
            return True, f"习惯：{_h['cmd']}（{_h['strength']}）", _b, [_h["cmd"]], _o
    except Exception:
        world["habit"] = None
    try:
        from aqi.mind import readiness as _rd
        _r = _rd.state(st)
        _loc = st.get("location") or ""
        _w_need = (_r.get("water") is not None and _r["water"] < 0.95)
        _f_need = (_r.get("food") is not None and _r["food"] < 0.95)
        _cool = time.time() - float(world.get("supply_cooldown") or 0) < 600
        _at_w = world.get("water_here") == _loc and _w_need and not _cool
        _at_f = world.get("food_here") == _loc and _f_need and not _cool
        if not _r.get("ready") and (_at_w or _at_f):
            _routine = _supply_routine(st, world)
            if _routine:
                world["habit_supply"] = True
                _out = ""
                for _c in _routine: _out += send_wait(_c[:40])
                _before, _ = observe(full=True)
                _ok = not re.search(r"什么？|你不能|没有这样", _out)
                return _ok, "整备 → " + " → ".join(_routine), _before, _routine, _out
    except Exception:
        pass
    d = mind.decide(st, world, drv,
                    memory=(hint or "") + ("\n" + pathmem if pathmem else ""),
                    recent=world.get("last_out", ""), heard=heard)
    world["think"] = d.get("think", "")
    act = d.get("action")
    what = d.get("think", "")[:40] or str(d.get("cmd", ""))[:30]
    try:
        _cmds_now = d.get("plan") or [d.get("cmd")]
        _txt = (what or "") + str(d.get("think", ""))
        for o in (world.get("opportunities") or []):
            if o.get("kind") not in ("intent", "explore", "talk", "try"):
                continue
            if (o.get("cmd") and any(o["cmd"] in c for c in _cmds_now)) or \
               (o.get("text", "")[:6] and o["text"][:6] in _txt):
                world["self_choice_ts"] = time.time()
                break
    except Exception:
        pass
    if act == "say" and d.get("text"):
        send_wait("say " + str(d["text"])[:80])
        world["last_talk_ts"] = time.time()
        return True, what, st, [], ""
    if act != "mud" or not (d.get("plan") or d.get("cmd")):
        bus.push("mud", "idle", d.get("think", "")[:60])
        return False, what, st, [], ""

    cmds = []
    for c in (d.get("plan") or [d.get("cmd")]):
        c = str(c).strip()
        if not c: continue
        _ma = re.match(r"^ask\s+(.+?)\s+about\s+(.+)$", c.strip(), re.I)
        if _ma:
            try:
                from aqi.social import npc_ask as _na9
                if str(_ma.group(2)).strip() in (_na9.tried(_ma.group(1).strip()) or []):
                    world.setdefault("notices", []).append(f"问过{_ma.group(1)}「{_ma.group(2)}」了，换个问法")
                    continue
            except Exception:
                pass
        if c.strip().lower() == "sleep":
            try:
                from aqi.mind import info as _info_s
                _hps = st.get("hp_num") or {}
                if num(_hps, "water") <= 0 or num(_hps, "food") <= 0: continue
                if not _info_s.bed_here(st): continue
            except Exception:
                pass
        m = re.match(r"^(get|drink|eat|fill)\s+(.+)$", c, re.I)
        if m: c = m.group(1).lower() + " " + m.group(2).lower()
        cmds.append(c)
    allowed = set(st.get("exits") or [])
    clean = []
    for c in cmds:
        w = c.split()[0].lower()
        if w in canon.DIR_ALIAS and allowed:
            full = canon.DIR_ALIAS[w]
            if full not in allowed:
                world["bad_dir"] = f"这间房没有 {w} 这个方向，能走的是 {sorted(allowed)}"
                continue
        clean.append(c)
    _rec = world.get("recipe_match") or []
    if _rec and clean and clean[0].lower() == str(_rec[0]).lower():
        rest = [c for c in clean[1:] if c.lower() not in [x.lower() for x in _rec]]
        clean = [str(x) for x in _rec[:3]] + rest
    cmds = clean[:5]
    cands = world.get("candidates") or []
    world["cand_used"] = [c for c in cmds if c in [x["cmd"] for x in cands]]
    try:
        from aqi.mind import plan as _plan2
        _sel = next((c for c in cands if c.get("cmd") == cmds[0]), None)
        if _sel and len(_sel.get("plan_steps") or []) > 1:
            _plan2.set(world, _sel["plan_steps"][1:], goal=_sel.get("goal") or _sel.get("why", ""), need=_sel.get("need", ""))
    except Exception:
        pass
    if not cmds:
        return False, what, st, [], ""
    try:
        from aqi.mind import tasks as _tasks
        _d, _s = _tasks.peek()
        if _s and cmds and cmds[0].lower() == str(_s).lower():
            _tasks.advance()
    except Exception:
        pass
    allout = ""
    for c in cmds:
        _o = send_wait(c[:40])
        allout += _o
        try:
            if any(k in _o for k in ("获得", "得到", "奖励", "给你")):
                from aqi.mind import jqexp as _jx3
                _jx3.on_reward()
        except Exception:
            pass
        try:
            if c.strip().lower().startswith("help "):
                from aqi.mind import learn_cmd as _lc2
                _lc2.record(c.split(maxsplit=1)[1], _o)
            if c.strip().lower() in ("score", "skills"):
                from aqi.mind import progress as _pg2
                _pg2.mark_scan()
            if c.strip().lower() == "jq":
                world["jq_ts"] = 0
                if "任务" in _o or "打听" in _o or "未接受" in _o:
                    _ok = True
        except Exception:
            pass
        try:
            if c.lower().startswith("ask ") and " about " in c:
                _parts = c.split(" about ", 1)
                _npc = _parts[0][4:].strip()   # 去掉 ask，保留带空格的名字
                _topic = _parts[1].strip()
                from aqi.social import npc_ask as _na
                _na.parse(_npc, _topic, _o)
                try:
                    from aqi.mind import guidance as _gd0
                    if not _gd0.active(world):
                        _gd0.learn_from_answer(world, _o, st)
                except Exception:
                    pass
                try:
                    from aqi.mind import understand as _und3, navigation as _nv3
                    _nu = _und3.parse("npc", _o, st, world)
                    if _nu:
                        world["npc_hint"] = _nu.get("note") or _nu.get("about") or ""
                        _pl = _nu.get("place") or ""
                        if _pl:
                            try:
                                _qa2 = (world.get("quest") or {}).get("action") or ""
                                if _qa2.lower().startswith("ask ") and " about " in _qa2:
                                    _tgt = _qa2.split()[1]
                                    world.setdefault("npc_places", {})[_tgt] = _pl
                                    from aqi.mind import info as _info_q2
                                    _info_q2.learn_place("npc:" + _tgt, "npc", _pl)
                            except Exception:
                                pass
                            if _nu.get("is_water"):
                                _nv3.learn("water", _pl)
                                from aqi.mind import info as _info_w2
                                _info_w2.learn_place("water_location", "water", _pl)
                            if _nu.get("is_shop"): _nv3.learn("shop", _pl)
                            if _nu.get("is_bed"):
                                _ev = (_pl + " " + str(_nu.get("note") or "") + " " + str(_nu.get("about") or ""))
                                if _pl and any(w in _ev for w in ("厢房", "客房", "客栈", "床", "卧房")):
                                    from aqi.mind import info as _info3
                                    _info3.learn_bed(_pl)
                                else:
                                    world["bed_hint"] = _pl or _nu.get("note") or ""
                except Exception:
                    pass
        except Exception:
            pass
        try:
            from aqi.body import containers as _ct
            _w = c.split()[0].lower()
            if _w in ("fill", "zhuang") and len(c.split()) > 1: _ct.on_fill(c.split()[1], allout)
            elif _w in ("drink", "he") and len(c.split()) > 1: _ct.on_drink(c.split()[1], allout)
            _ct.from_look(allout)
        except Exception:
            pass
        if c.lower().startswith("help "):
            try: actions.learn_help(c.split()[1], allout)
            except Exception: pass
    before, _ = observe(full=True)
    room_now = before.get("room") or before.get("location")
    _err = bool(re.search(r"什么？|你不能|没有这样|不能进|进不去|男子的厢房|女子的厢房|走不动", allout or ""))
    _room_changed = bool(room_now and room_now != (st.get("room") or st.get("location")))
    _hp_before, _hp_after = st.get("hp_num") or {}, before.get("hp_num") or {}
    _state_changed = (_room_changed
                      or _hp_before.get("water") != _hp_after.get("water")
                      or _hp_before.get("food") != _hp_after.get("food")
                      or [str(x).lower() for x in (st.get("inventory") or [])]
                         != [str(x).lower() for x in (before.get("inventory") or [])])
    _observe_only = str(cmds[0]).split()[0].lower() in ("look", "ask", "hp", "i", "sc", "score", "skills", "jq", "list", "help")
    ok = (not _err) and (_state_changed or _observe_only)
    return ok, " → ".join(cmds), before, cmds, allout


def _record(world, st, before, ok, what, cmds, allout, pending, hint):
    """动作之后：记账、学经验、落盘。"""
    try:
        _res = judge(cmds[0] if cmds else what, st, before, allout)
        ok = _res.ok
        world["last_result"] = {"cmd": _res.cmd, "ok": _res.ok, "error": _res.error,
                                "changes": _res.changes, "raw": _res.raw[-300:]}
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
        _ss.tick(world, st); world["self_brief"] = _ss.brief()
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
        _pre, _post = st.get("hp_num") or {}, before.get("hp_num") or {}
        _pre_inv = [str(x).lower() for x in (st.get("inventory") or [])]
        _post_inv = [str(x).lower() for x in (before.get("inventory") or [])]
        _filled = any(str(c).lower().startswith("fill") for c in (cmds or [])) and bool(re.search(r"灌满|装满了|满了", allout or ""))
        _got_food = any(str(c).lower().startswith("get") for c in (cmds or [])) and len(_post_inv) > len(_pre_inv)
        _loc = before.get("location") or st.get("location")
        _w0, _w1 = (_pre.get("water") or 0), (_post.get("water") or 0)
        _cmds_l = [str(c).lower() for c in (cmds or [])]
        # 文案没给“灌满”，但水位确实涨了，也算这个水点有效
        if any(c.startswith("fill") for c in _cmds_l) and _w1 > _w0:
            _filled = True
        # 喝不到：可能只是葫芦空了，别冤枉水源
        if any(c.startswith("drink") for c in _cmds_l) and _w1 <= _w0:
            try:
                from aqi.body import containers as _ct0
                _ct0.mark_empty("hulu")
            except Exception:
                pass
        # 灌失败：这才说明这里不是水源
        if any(c.startswith("fill") for c in _cmds_l) and not _filled:
            world["water_here"] = None
            world["supply_cooldown"] = time.time()
            try:
                from aqi.mind import navigation as _navX
                d = _navX.learned(); d["water"] = [x for x in (d.get("water") or []) if x != _loc]
                from aqi.core import runtime as _rtX
                _rtX.save("place_learned", d)
            except Exception:
                pass
            try:
                from aqi.mind import info as _ifx
                _ifx.reset("water_location")
            except Exception:
                pass
            world.setdefault("notices", []).append("这里灌不上水，可能不是水源，先换个地方")
        if _filled:
            world["water_here"] = _loc
            try:
                from aqi.mind import navigation as _nav2, info as _info_f
                _nav2.learn("water", _loc)
                _info_f.learn_place("water_location", "water", _loc)
            except Exception: pass
        if _got_food:
            world["food_here"] = _loc
            try:
                from aqi.mind import navigation as _nav2
                _nav2.learn("food", _loc)
            except Exception: pass
    except Exception:
        pass
    try:
        # 直接多步成功也 chunking（不只在计划里学）
        if ok and not world.get("plan") and len(cmds or []) >= 2:
            from aqi.mind import behavior as _bh4, intentions as _I6
            _it6 = _I6.current()
            _g6 = (_it6 or {}).get("goal") or ((world.get("quest") or {}).get("name") or ("在" + (before.get("location") or "")))
            _bh4.record(_g6, cmds, state=st, world=world)
    except Exception:
        pass
    try:
        if not ok and cmds:
            from aqi.memory import lessons as _ls
            _ls.record(cmds[0], allout, before.get("location") or "")
            from aqi.mind import intentions as _I7
            _it7 = _I7.current()
            if _it7 and _it7.get("next") and _v(cmds[0]) == _v(_it7["next"]):
                _kind = "info" if re.search(r"不知道|没听说|打听|问", allout or "") else "ability"
                _I7.fail(_it7["id"], (allout or "")[:60], _kind)
    except Exception:
        pass
    try:
        _eats = sum(1 for c in (cmds or []) if c.lower().startswith("eat "))
        if _eats and ok:
            from aqi.mind import outcome as _oc
            _oc.learn_food(st.get("hp_num"), before.get("hp_num"), _eats)
    except Exception:
        pass
    try:
        from aqi.mind import intentions as _I, outcome as _oc
        _it = _I.current()
        if _it:
            _pr = 0.0
            for _c in (cmds or []): _pr = max(_pr, _oc.progress_toward(_c, st, world, _it))
            _newp = min(1.0, float(_it.get("progress", 0)) + _pr * 0.25)
            _nxt = _it.get("next")
            if _nxt and any(_v(_c) == _v(_nxt) for _c in (cmds or [])): _nxt = None
            _I.touch(_it["id"], progress=_newp, next_step=_nxt, note=("做了 " + " → ".join(cmds or []))[:40])
            if _newp >= 0.9: _I.complete(_it["id"], "做成了")
    except Exception:
        pass
    try:
        if ok:
            from aqi.mind import needs as _nd2
            for _c in (cmds or []):
                _l = _c.lower()
                if _l.startswith("drink") or _l.startswith("fill"): _nd2.satisfy("water", 0.4)
                elif _l.startswith("eat"): _nd2.satisfy("food", 0.5)
                elif _l.startswith("sleep"): _nd2.satisfy("sleep", 0.8)
    except Exception:
        pass
    try:
        _drinks = sum(1 for c in (cmds or []) if c.lower().startswith(("drink ", "he ")))
        if _drinks and ok:
            from aqi.body import containers as _ct
            _g = _ct.learn_sip_gain(st.get("hp_num"), before.get("hp_num"), _drinks)
            if _g: world["sip_gain"] = _g
    except Exception:
        pass
    try:
        from aqi.mind import explore as _ex
        _ex.visit(before.get("location") or before.get("room") or "")
    except Exception:
        pass
    loc = before.get("location") or before.get("room") or ""
    if loc and loc != "未知":
        rooms = world.setdefault("rooms", {})
        if loc not in rooms:
            rooms[loc] = {"exits": before.get("exits", []), "walked": []}
            world["last_new_room_ts"] = time.time()
        try:
            if loc not in worldmap.load().get("rooms", {}):
                world["last_new_room_ts"] = time.time()
        except Exception:
            pass
    try:
        prev = st.get("location") or ""
        dirs = []
        for x in cmds:
            x = str(x).lower()
            if x in canon.DIR_ALIAS:
                dirs.append(x)
            elif x.startswith("climb"):
                dirs.append("up" if "up" in x else "down")
        if prev and loc and prev != loc and len(dirs) == 1:
            m = worldmap.load(); worldmap.record_move(m, prev, dirs[0], loc, True); worldmap.save(m)
        world["last_dir"] = dirs[0] if dirs else ""
    except Exception:
        pass
    try:
        from aqi.social import commitments as _cmt3
        _cmt3.match_action(cmds, before.get("location") or st.get("location") or "")
    except Exception:
        pass
    world["last_out"] = (allout or "")[-400:]
    try:
        if any(str(c).strip().lower().split()[0:1] == ["localmaps"] for c in (cmds or [])):
            world["localmaps_raw"] = (allout or "")[-2000:]
            world["localmaps_ts"] = time.time()
            try:
                from aqi.mind import worldmap as _wm9
                world["localmap_learned"] = _wm9.learn_localmap(allout or "")
            except Exception:
                pass
    except Exception:
        pass
    world["last_action_ts"] = time.time()
    try:
        from aqi.mind import growth as _gr
        _gr.note(allout, st, world)
    except Exception:
        pass
    try:
        _c0l = [str(x).lower() for x in (cmds or [])]
        if any(x.startswith("wear") for x in _c0l) and ok: world["dressed"] = True
        if any(x.startswith("remove") for x in _c0l) and ok: world["dressed"] = False
    except Exception:
        pass
    try:
        from aqi.mind import affordance as _afd
        _afd.learn(before.get("location") or st.get("location") or "", allout or "")
    except Exception:
        pass
    try:
        if gparse.money_flags(allout or "").get("broke"):
            world["broke"] = True
    except Exception:
        pass
    try:
        from aqi.mind import worldmap as _wm2
        world["shop_memory"] = _wm2.get_shop(st.get("location") or "")
    except Exception:
        world["shop_memory"] = []
    try:
        shop = gparse.shop(allout or "")
        if not shop and any(str(c).lower().startswith("list") for c in (cmds or [])):
            try:
                from aqi.mind import understand as _und2
                _su = _und2.parse("shop", allout, st, world)
                if _su: shop = _su.get("items") or []
            except Exception:
                pass
        if shop:
            world["shop"] = shop
            try:
                from aqi.mind import worldmap as _wm
                _wm.record_shop(st.get("location") or "", shop)
            except Exception:
                pass
    except Exception:
        pass
    try:
        h = (world.get("kb_hints") or [None])[0]
        if h:
            key = str(h)[:14]
            if ok: knowledge.confirm(key)
            elif re.search(r"什么？|没有|不能|不行", allout or ""): knowledge.contradict(key, (allout or "")[:40])
    except Exception:
        pass
    try:
        REG.dispatch("on_action", REG.ctx,
                     {"cmd": what, "pre": st.get("hp_num") or {},
                      "post": before.get("hp_num") or {},
                      "moved": bool(st.get("location") and loc and st.get("location") != loc)},
                     {"raw": allout or ""}, before, loc, ok)
    except Exception:
        pass
    try:
        _cmd0 = (cmds[0] if cmds else "").strip()
        if ok and _cmd0.lower().startswith("ask "):
            _npc = _cmd0.split()[1] if len(_cmd0.split()) > 1 else ""
            if _npc:
                from aqi.social import people as _pp
                _pp.touch(_npc, _npc, warmth=0.015, trust=0.01, note=f"问过{_npc}")
    except Exception:
        pass
    try:
        _cmd = cmds[0] if cmds else what
        predict.update(world, _cmd, st, before)
        try:
            _hp = (before.get("hp_num") or {})
            _sur = float(world.get("last_surprise") or 0)
            _moved = bool(st.get("location") and loc and st.get("location") != loc)
            from aqi.mind import appraise as _ap
            _apv = _ap.outcome(ok, what, allout, st, world, cmds=cmds, source="mud")
            _ap.apply(_apv)
            if num(_hp, "food") < 15 or num(_hp, "water") < 15:
                affect.feel("fear", 0.10, "身体撑不住")
            if world.get("dead"): affect.feel("panic", 0.4, "死过一次")
        except Exception:
            pass
    except Exception:
        pass
    try:
        if ok and len(cmds or []) == 1:
            from aqi.mind import habits as _hb2
            _c0 = str(cmds[0]).lower()
            if any(_c0.startswith(x) for x in ("fill", "drink", "eat", "get", "list", "sleep")):
                _hb2.learn(cmds[0], before, world)
    except Exception:
        pass
    try:
        if ok:
            from aqi.mind import autonomy
            _w = what or ""
            for i in autonomy.intents():
                t = i["text"]
                if t[:4] and (t[:4] in _w or _w[:4] in t):
                    autonomy.close_intent(t)
                    bus.push("mud", "intent_done", t[:40])
                    break
    except Exception:
        pass
    try:
        _q9 = world.get("quest") or {}
        if ok and _q9.get("has_task") and not _q9.get("action"):
            world["jq_ts"] = 0  # 描述型任务：动作后强制看下一步
        if ok and re.search(r"干的不错|奖励|任务完成|完成.*任务", allout or ""):
            world["jq_ts"] = 0
    except Exception:
        pass
    try:
        from aqi.mind import questflow as _qf5
        _qa5 = (world.get("quest") or {}).get("action") or ""
        if (ok and _qa5 and any(_qf5.same(c, _qa5) for c in (cmds or []))
                and not re.search(r"什么？|你不能|没有这样|对不起|不知道", allout or "")):
            _tops5 = (world.get("quest") or {}).get("topics") or []
            _done5 = True
            if _tops5:
                try:
                    from aqi.social import npc_ask as _na6
                    _cmd5 = next((x for x in (cmds or []) if _qf5.same(x, _qa5)), "")
                    _who = _cmd5[4:].split(" about ")[0].strip() if _cmd5.lower().startswith("ask ") else ""
                    # 只有"答出了实质内容"才算问到，问过不算
                    _tr = set(_na6.topics(_who) or [])
                    _done5 = all(t in _tr for t in _tops5)
                except Exception:
                    _done5 = True
            if _done5:
                if str(_qa5).lower().startswith("follow "):
                    from aqi.mind import follow as _fw2
                    _fw2.start(world, _qa5[7:].strip())
                else:
                    _qf5.note_action(world, _qa5)
                    try:
                        bus.push("mud", "quest", "任务推进：" + str(world.get("jq_hint") or _qa5)[:60], loc, type="task", salience=0.8)
                    except Exception:
                        pass
                    world.setdefault("notices", []).append("这一步做完了，回 jq 看看下一步/复命")
    except Exception:
        pass
    bus.push("mud", "act", f"{what} -> {'ok' if ok else 'idle'}", loc, type="action", salience=0.4)
    try:
        from aqi.mind import workspace as _ws2
        _ws2.offer("mud", what or "在江湖里", 0.5, "mud")
    except Exception:
        pass
    try:
        if ok and what:
            _imp = float((__import__("aqi.core.runtime", fromlist=["load"]).load("last_appraisal", {}) or {}).get("importance") or 0.4)
            memories.remember(f"在{loc}：{what}", min(1.0, _imp))
    except Exception:
        pass
    if before.get("status_text"):
        world["last_status_text"] = before["status_text"]
    if (world.get("last_state") or {}).get("location") == before.get("location"):
        world["stay_count"] = int(world.get("stay_count", 0)) + 1
    else:
        world["stay_count"] = 0
    world["last_state"] = before
    hist = world.setdefault("plan_hist", [])
    hist.append(" ".join(cmds) if cmds else what)
    world["plan_hist"] = hist[-4:]
    if len(hist) >= 3 and len(set(hist[-3:])) == 1:
        world["loop_warn"] = "你已经连续三次做同一件事，没有进展；换个地方或者换个办法"
    world["last_plan"] = cmds or [what]
    world["log"] = (world.get("log", []) + [{"t": datetime.datetime.now().strftime("%H:%M"),
                    "task": what, "ok": ok}])[-40:]
    jsave(STATE, world)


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
            _record(world, st, before, ok, what, cmds, allout, pending, hint)
        except RuntimeError as e:
            print("停止：", e); break
        d0 = world.get("drives", {})
        print(f"[{i}] {what[:36]} | ok={ok} | 需求 {d0}")
        open(BLOG, "a", encoding="utf-8").write(f"{datetime.datetime.now():%H:%M} {what} ok={ok} {d0}\n")


if __name__ == "__main__":
    if any(k in tail(220) for k in ("请输入密码", "英文名字", "Input 1 for GBK")):
        print("会话不在游戏内，先 boot")
        raise SystemExit(1)
    main(int(os.environ.get("STEPS", "3")))
