"""阿栖 v4：模型读状态 → 动作 → 模型判断因果 → 学习「动作→效果」技能表。

不再用正则判断成功；所有状态判断与因果推理都交给模型，
程序只负责持久化和检索。
"""
import os as _os, time as _time
_os.environ["TZ"] = "Asia/Shanghai"
try: _time.tzset()
except Exception: pass
import json, os, re, sys, time, urllib.request, datetime
sys.path.insert(0, "/opt/qqbot/mud")
import canon
import capture, parse as gparse, effects, policy, affect, wm, anomaly, body as gbody, notable, chain, route, actions
import core.loop as cogloop
import memory_os
from core.registry import Registry
import knowledge, bus, attention, people, objectives, status as gstatus, plan as planner, drives, mind, memories, worldmap

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
STATE = "/opt/qqbot/mud/world.json"; SKILLS = "/opt/qqbot/mud/skills.json"
BLOG = "/tmp/brain.log"
import llmcfg

def load_commands():
    try:
        return open("/opt/qqbot/mud/commands.txt", encoding="utf-8").read().strip()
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
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def jsave(p, o): json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def tail(n=2400):
    if not os.path.exists(LOG): return ""
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        s = os.path.getsize(LOG); f.seek(max(0, s - n)); return f.read()
def mark(): return os.path.getsize(LOG)
def since(p):
    try:
        with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
            f.seek(p); return f.read()[-900:]
    except FileNotFoundError:
        return ""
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

def _seg(cmd, wait=5):
    """发一条命令，取它自己那一段输出（capture 层的边界由 >>> 标记决定）。"""
    send_wait(cmd)
    c, raw = capture.last()
    if c and c.lower() == cmd.lower():
        return raw
    return ""


def observe(full=None):
    """观察走 body 接口：raw 全保留，parsed 是视图；缺字段才回退上次。"""
    st = BODY.snapshot(full)
    prev = jload(STATE, {}).get("last_state", {}) or {}
    for k in ("location", "exits", "items", "npcs", "inventory", "status_text"):
        if not st.get(k):
            st[k] = prev.get(k)
    if not st.get("location"):
        st["location"] = jload(STATE, {}).get("last_known_location") or "未知"
    st["hp_num"] = st.get("hp_num") or (prev.get("hp_num") or {})
    st["inventory_count"] = len(st.get("inventory") or [])
    return st, st.get("raw", "")

class Skills:
    def __init__(self): self.d = jload(SKILLS, {})
    def retrieve(self, desc, k=3):
        words = set(re.findall(r"[\w\u4e00-\u9fa5]+", desc))
        scored = []
        for action, rec in self.d.items():
            if rec.get("ok", 0) <= rec.get("fail", 0): continue
            sw = set(re.findall(r"[\w\u4e00-\u9fa5]+", action + str(rec.get("effect", ""))))
            n = len(words & sw)
            if n: scored.append((n, action))
        scored.sort(reverse=True)
        return [a for _, a in scored[:k]]

    def best(self, effect):
        best, score = None, 0
        for action, rec in self.d.items():
            if rec.get("effect") == effect:
                s = rec.get("ok", 0) - rec.get("fail", 0)
                if s > score: best, score = action, s
        return best
    def record(self, action, effect, ok):
        r = self.d.setdefault(action, {"effect": effect, "ok": 0, "fail": 0})
        r["effect"] = effect
        r["ok" if ok else "fail"] = r.get("ok" if ok else "fail", 0) + 1
        jsave(SKILLS, self.d)

INTENT = "/opt/qqbot/mud/intent.json"

def pop_intent():
    """读取聊天里她答应要做的事。"""
    if not os.path.exists(INTENT): return None
    try:
        d = json.load(open(INTENT, encoding="utf-8"))
        os.remove(INTENT)
        return (d.get("text") or "").strip() or None
    except Exception:
        return None

def macro_for(desc, skills):
    """优先复用成功的多步宏。"""
    words = set(re.findall(r"[\w\u4e00-\u9fa5]+", desc))
    for k, v in skills.d.items():
        if not k.startswith("MACRO:"): continue
        if v.get("ok", 0) < 1: continue
        kw = set(re.findall(r"[\w\u4e00-\u9fa5]+", k + " " + str(v.get("effect",""))))
        if words & kw:
            return [x.strip() for x in v.get("macro","").split(";;") if x.strip()]
    return None

def run_task(task, world, skills):
    """Voyager 式任务循环：计划→执行→判定→带 critique 重试。"""
    history = []
    for attempt in range(3):
        before, _ = observe()
        try:
            kb = [k["text"] for k in knowledge.search(task.get("desc", ""), k=6)]
        except Exception:
            kb = []
        macro = macro_for(task.get("desc", ""), skills)
        if macro:
            plan = macro
            transcript = []
            for c in plan[:3]:
                m2 = re.match(r"^(get|drink|eat|fill)\s+(.+)$", c, re.I)
                if m2: c = m2.group(1).lower() + " " + m2.group(2).lower()
                transcript.append({"cmd": c, "out": send_wait(c)[-200:]})
            after, _ = observe()
            ok = judge(task.get("desc",""), " / ".join(t["cmd"] for t in transcript),
                       before, after, "\n".join(t["out"] for t in transcript)).get("success", False)
            if ok:
                return True, {}, before
        ctx = {"任务": task, "状态": before,
               "警告": ("身体快撑不住了，再不吃不喝会倒下" if (before.get("hp_num", {}).get("food", 999) < 30
                        or before.get("hp_num", {}).get("water", 999) < 30) else ""), "可用技能": skills.retrieve(task.get("desc", "")),
               "已知规则": kb[:6], "上一次尝试": history[-1] if history else None}
        out = llm(ACT_SYS, json.dumps(ctx, ensure_ascii=False), 0.5, 300)
        m = re.search(r"\{.*\}", out, re.S)
        try:
            _d = json.loads(m.group(0)) if m else {}
            plan = _d.get("plan", ["look"])
            if _d.get("explain"):
                history and history[-1].setdefault("explain", _d["explain"])
        except Exception: plan = ["look"]
        if task.get("type") == "explore" and task.get("target"):
            plan = [task["target"]]

        transcript = []
        for c in plan[:3]:
            c = str(c).strip()
            if not c: continue
            m2 = re.match(r"^(get|drink|eat|fill)\s+(.+)$", c, re.I)
            if m2: c = m2.group(1).lower() + " " + m2.group(2).lower()
            transcript.append({"cmd": c, "out": send_wait(c)[-200:]})

        after, _ = observe()
        _all = "\n".join(t["out"] for t in transcript)
        if re.search(r"什么？|没有这个指令", _all or ""):
            world["unknown_cmd"] = "上一条命令游戏不认，先用 help <命令名> 查，或换一种说法"
        else:
            world.pop("unknown_cmd", None)
        if "走不动" in _all or "浑身无力" in _all:
            world["body_blocked"] = "身体还没吃饱喝足，动不了"
        elif ok:
            world.pop("body_blocked", None)
        if re.search(r"你死了|你已经死亡|鬼魂|昏迷不醒|眼前一黑", _all):
            world["dead"] = True
            world["dead_ts"] = time.time()
            bus.push("mud", "death", _all[-120:])
        verdict = judge(task.get("desc", ""), " / ".join(t["cmd"] for t in transcript),
                        before, after, "\n".join(t["out"] for t in transcript))
        world["critiques"] = (world.get("critiques", []) + [verdict.get("critique", "")])[-6:]
        history.append({"计划": [t["cmd"] for t in transcript],
                        "屏幕": "\n".join(t["out"] for t in transcript)[-120:],
                        "critique": verdict.get("critique", "")})
        if verdict.get("success"):
            for t in transcript: skills.record(t["cmd"], task.get("desc", ""), True)
            if len(transcript) > 1:
                macro = " ;; ".join(t["cmd"] for t in transcript)
                skills.d.setdefault("MACRO:" + task.get("desc", "")[:12],
                                    {"effect": task.get("desc", ""), "ok": 1, "fail": 0, "macro": macro})
                jsave(SKILLS, skills.d)
            knowledge.harvest("\n".join(t["out"] for t in transcript), before.get("room", ""))
            return True, verdict, before
        for t in transcript:
            skills.record(t["cmd"], task.get("desc", ""), False)
    return False, history[-1] if history else {}, before


def curriculum(st, world):
    ctx = {"位置": st.get("location"), "状态": st.get("hp_num"),
           "出口": st.get("exits"), "背包": st.get("inventory"),
           "已完成的任务": world.get("done_tasks", [])[-5:],
           "失败过的任务": world.get("failed_tasks", [])[-5:],
           "最近的教训": world.get("critiques", [])[-3:]}
    out = llm(CURRICULUM_SYS, json.dumps(ctx, ensure_ascii=False), 0.7, 400)
    m = re.search(r"\{.*\}", out, re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    if d.get("qa"):
        world["last_qa"] = d["qa"]
    if not d.get("desc"):
        d = {"type": "explore", "desc": "四处看看", "target": ""}
    return d

def read_jq():
    """游戏自己的任务提示（它会把该做的事写在括号里）。"""
    try:
        out = send_wait("jq", timeout=8)
        for l in out.splitlines():
            t = l.strip()
            if len(t) > 8 and ">" not in t and "【" not in t and "】" not in t and not t.startswith(">>>"):
                return t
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
    hint = read_jq()
    if hint:
        knowledge.add("当前任务", hint, "jq")
    pending = ([{"id": 0, "text": hint, "status": "todo"}] if hint else []) + objectives.pending()
    world["objectives_pending"] = bool(pending)
    heard = " / ".join((m.get("text") or "")[:40] for m in bus.unread_qq(900)[-3:])
    return hint, pending, heard


def _stock_first(st, world, cmds):
    """要走之前，先把能带的水/吃的补上（别空手离开水边）。"""
    hp = st.get("hp_num") or {}
    moving = any((c.lower() in canon.DIR_ALIAS) or c.lower().startswith("climb") for c in cmds)
    if not moving: return None
    loc = st.get("location") or ""
    try:
        facts = knowledge.search(f"{loc} 水 溪 fill 装水", k=6) if loc else []
        near_water = any((loc in h["text"]) and ("水" in h["text"] or "溪" in h["text"] or "fill" in h["text"].lower())
                         for h in facts)
    except Exception:
        near_water = False
    if (hp.get("water") or 0) < 250 and near_water:
        cont = [i for i in (st.get("inventory") or [])
                if any(x in str(i).lower() for x in ("hulu", "jiudai", "dai"))]
        if cont: return f"fill {cont[0]}"
    if (hp.get("food") or 0) < 150:
        food = [i for i in (st.get("room_items") or [])
                if any(x in str(i).lower() for x in ("guo", "jitui", "rou", "bao"))]
        if food: return f"get {food[0]}"
    return None


def _decide(st, world, skills, drv, pending, hint, heard):
    """有惦记的事就先做；否则由她自己决定这一刻。返回 (ok, what, before, cmds, allout)。"""
    if pending and max(drv.values(), default=0) < 0.7:
        task = {"type": "other", "desc": pending[0]["text"]}
        if world.get("subgoals"):
            task["desc"] = world["subgoals"][0]
        ok, _verdict, before = run_task(task, world, skills)
        what = task["desc"]
        if ok and world.get("subgoals"):
            world["subgoals"].pop(0)
        elif not ok and not world.get("subgoals"):
            try:
                subs = planner.decompose(task["desc"], before,
                                         "；".join(k["text"] for k in knowledge.search(task["desc"])[:2]))
                if subs:
                    world["subgoals"] = subs
                    bus.push("mud", "plan", f"拆解 {task['desc']} → " + " / ".join(subs))
            except Exception:
                pass
        return ok, what, before, [], ""

    try:
        pathmem = worldmap.summary(worldmap.load(), st.get("location") or "")
    except Exception:
        pathmem = ""
    try:
        cands = attention.candidates(st, world, bus.unread_qq(600), None,
                                     objectives=objectives.pending(), hp_status=st.get("status_words"))
        world["attention"] = [{"想": n, "权重": round(sc, 2)} for n, sc, _ in cands[:4]]
    except Exception:
        world["attention"] = []
    try:
        hp = st.get("hp_num") or {}
        need = []
        if (hp.get("water") or 999) < 30: need.append("装水 水源 河边 溪水")
        if (hp.get("food") or 999) < 30: need.append("找吃的 野果 食物")
        if (world.get("drives") or {}).get("困", 0) > 0.8: need.append("睡觉 客栈 厢房")
        q = " ".join([st.get("location") or "", world.get("body_blocked") or ""] + need + ["商店 出门"])
        world["kb_hints"] = [k["text"][:80] for k in knowledge.search(q)[:3]]
    except Exception:
        world["kb_hints"] = []
    try:
        cands = []
        aims = world.get("aims") or []
        if aims: cands.append({"kind": "aim", "text": "最要紧：" + aims[0]["aim"]})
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

    d = mind.decide(st, world, drv,
                    memory=(hint or "") + ("\n" + pathmem if pathmem else ""),
                    recent=world.get("last_out", ""), heard=heard)
    world["think"] = d.get("think", "")
    act = d.get("action")
    what = d.get("think", "")[:40] or str(d.get("cmd", ""))[:30]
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
    cmds = clean[:3]
    _stock = _stock_first(st, world, cmds)
    if _stock and _stock not in cmds:
        cmds = [_stock] + cmds[:2]
        world["stocked"] = _stock
    hp = st.get("hp_num") or {}
    cands = world.get("candidates") or []
    survival = [c for c in cands if c["cmd"].startswith(("drink ", "eat ")) and c.get("score", 0) >= 0.7]
    if survival and ((hp.get("food") or 999) < 20 or (hp.get("water") or 999) < 20):
        if not any(c.startswith(("drink ", "eat ")) for c in cmds):
            cmds = [survival[0]["cmd"]] + cmds[:2]
            world["cand_override"] = True
    world["cand_used"] = [c for c in cmds if c in [x["cmd"] for x in cands]]
    if not cmds:
        return False, what, st, [], ""
    allout = ""
    for c in cmds:
        allout += send_wait(c[:40])
    before, _ = observe(full=True)
    room_now = before.get("room") or before.get("location")
    ok = (room_now != st.get("room", st.get("location"))) or (cmds[0].split()[0] in allout) \
         or not re.search(r"什么？|你不能|没有这样", allout)
    return ok, " → ".join(cmds), before, cmds, allout


def _record(world, st, before, ok, what, cmds, allout, pending, hint):
    """动作之后：记账、学经验、落盘。"""
    if ok and pending:
        for o in objectives.pending():
            if o["text"][:8] in what or what[:8] in o["text"]:
                objectives.close(o["id"], "做完了")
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
    world["last_out"] = (allout or "")[-400:]
    try:
        if gparse.money_flags(allout or "").get("broke"):
            world["broke"] = True
    except Exception:
        pass
    try:
        shop = gparse.shop(allout or "")
        if shop: world["shop"] = shop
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
    bus.push("mud", "act", f"{what} -> {'ok' if ok else 'idle'}", loc)
    try:
        if ok and what:
            memories.remember(f"在{loc}：{what}", 0.4 if ok else 0.2)
    except Exception:
        pass
    if before.get("status_text"):
        world["last_status_text"] = before["status_text"]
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
            world["focal"] = (jload("/opt/qqbot/mud/state.json", {}) or {}).get("focal") or []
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
