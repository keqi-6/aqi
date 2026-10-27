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
import capture, parse as gparse, effects, policy, affect, wm, anomaly, body as gbody, notable, chain, route, actions
from core.registry import Registry
import knowledge, bus, attention, people, objectives, status as gstatus, plan as planner, drives, mind, memories, worldmap

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
STATE = "/opt/qqbot/mud/world.json"; SKILLS = "/opt/qqbot/mud/skills.json"
BLOG = "/tmp/brain.log"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"
MODEL = "deepseek-chat"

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
    last = None
    for _try in range(3):
        try:
            return _llm_once(sys, user, temp, mx)
        except Exception as e:
            last = e; time.sleep(2 + _try * 2)
    raise last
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

def _llm_once(sys, user, temp, mx):
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": sys}, {"role": "user", "content": user}],
        "temperature": temp, "max_tokens": mx}).encode()
    req = urllib.request.Request(API, data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    _r = json.load(urllib.request.urlopen(req, timeout=60))
    _log_usage("brain", _r.get("usage") or {})
    return _r["choices"][0]["message"]["content"].strip()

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

STATE_SYS = """读这段中文 MUD 屏幕（含[背包]和[状态]两段），输出结构化状态 JSON：
{"location":"房间名",
 "thirst":"渴/不渴/未知","hunger":"饿/不饿/未知","hp":"满/受伤/未知",
 "inventory":["身上物品名，不要数量"],"inventory_count":数字,
 "exits":["方向"],"room_items":["地上物品名，不要数量"]}
要求：
- [背包] 段里列出什么就写进 inventory，例如 "葫芦(Hulu)×9  野果(Ye guo)"
  → inventory=["Hulu","Ye guo"]，inventory_count=10；不要数量、不要中文名
- 忽略边框线和图标，只认物品名和括号里的英文
- 看不出就写 未知 / 空数组
- 只输出 JSON"""

JUDGE_SYS = """你在判断一个动作有没有产生预期效果。
给你：目标、动作、动作前的状态、动作后的状态、动作之后的屏幕文字。
输出 JSON：{"success":true/false,"effect":"效果名，如 解渴/移动/拾取/无",
 "evidence":"一句话依据","critique":"如果失败，下一次该怎么改（一句话）"}
要求：必须依据状态或屏幕文字的**实际变化**判断，不能因为动作发出去了就算成功。"""

EFFECT_SYS = """根据目标和动作，用一个词概括这个动作想要达成的效果（例如 解渴、充饥、移动到新房间、拾取物品、打听消息）。
只输出这个效果词，不要其他内容。"""

CURRICULUM_SYS = """先自问三个问题（我在哪？我缺什么？下一步最该做什么？），再给出一个任务。
输出 JSON：
{"qa":[["问题","回答"],["问题","回答"],["问题","回答"]],
 "type":"explore|survive|quest|other",
 "desc":"一句人话任务",
 "target":"方向或物品英文名，没有就空",
 "verify":"怎么算完成"}
要求：任务要具体、单个、当步可做；不要重复「已完成」里的；避开「失败过」里做过的事。"""

ACT_SYS = """你要先解释、再计划、最后给命令。
输出 JSON：{"explain":"上一轮为什么失败/现在缺什么（一句话）","plan":["命令1","命令2"]}
命令：look / 方向(n s e w) / get <英文名> / fill <容器> / drink <容器> / eat <食物> / ask <人> about <事> / jq
如果给了「学过的经验」，优先照它做。
「这些做法已经失败过」里的命令绝对不要再用，必须换一种做法。
不确定某条命令怎么用时，先 help <命令> 查。
【可用命令（来自游戏源码）】
""" + COMMANDS

def snap():
    """主动采集：背包 + 气血/饥渴。"""
    inv = send_wait("i")
    hp = send_wait("hp")
    return "\n[背包]\n" + inv[-450:] + "\n[状态]\n" + hp[-600:]

def parse_hp(text):
    """解析 pkuxkx 的 hp 框：│【食物】 -1  / 300 [饥饿] │"""
    def num(pat):
        m = re.search(pat, text)
        return int(m.group(1)) if m else None
    out = {
        "food":     num(r"【食物】\s*(-?\d+)"),
        "max_food": num(r"【食物】\s*-?\d+\s*/\s*(\d+)"),
        "water":    num(r"【饮水】\s*(-?\d+)"),
        "max_water":num(r"【饮水】\s*-?\d+\s*/\s*(\d+)"),
        "qi":       num(r"【气血】\s*(-?\d+)"),
        "eff_qi":   num(r"【气血】\s*-?\d+\s*/\s*(\d+)"),
        "jing":     num(r"【精神】\s*(-?\d+)"),
        "jingli":   num(r"【精力】\s*(-?\d+)"),
    }
    return {k: v for k, v in out.items() if v is not None}

def parse_room(text):
    """硬解析 look：房间名 / 出口 / 地上物品。"""
    room = ""
    for line in text.splitlines():
        l = line.strip()
        m = re.match(r"^([^\s\-]{2,14})\s*-\s*$", l)
        if m: room = m.group(1)
    exits = []
    m = re.search(r"(?:方向|出口)有\s*([^\n。]+)", text)
    if m:
        exits = re.findall(r"north|south|east|west|up|down|n|s|e|w|u|d", m.group(1))
    items = []
    for line in text.splitlines():
        m = re.match(r"^\s*(?:[一二三四五六七八九十百]+|\d+)\s*(?:个|枚|件|把|张|块|只|本|条)?\s*[\u4e00-\u9fa5]{1,6}\(([A-Za-z][A-Za-z ]{1,16})\)", line)
        if m:
            en = m.group(1).strip()
            if en and en not in items: items.append(en)
    return {"room": room, "exits": exits, "items": items}

NOISE_IDS = {"river", "path", "look", "air", "lake", "hulu", "ye guo", "guo", "shui"}

def parse_npcs(text):
    """在场的人：中文名(English id)，并且该行不是物品/描述。"""
    out = []
    for line in text.splitlines():
        l = line.strip()
        if not l or l.startswith(("你可以", "这里", "耳边", "山谷")):
            continue
        if re.match(r"^\s*[一二三四五六七八九十\d]+", l):   # 物品行
            continue
        for cn, en in re.findall(r"([\u4e00-\u9fa5]{2,8})\(([A-Za-z][A-Za-z ]{1,14})\)", l):
            en = en.strip()
            if en.lower() in NOISE_IDS or en in out:
                continue
            out.append(en)
    return out[:6]

def parse_inv(text):
    """从背包框里硬解析物品：中文名(英文ID)×数量"""
    got = []
    for cn, en, cnt in re.findall(r"([\u4e00-\u9fa5]{1,6})\(([A-Za-z][A-Za-z ]{1,16})\)(?:×\s*(\d+))?", text):
        en = en.strip()
        if en and en not in got:
            got.append(en)
    return got

_OBS_N = {"n": 0}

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

def read_state(screen):
    out = llm(STATE_SYS, screen, 0.1, 400)
    m = re.search(r"\{.*\}", out, re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    d.setdefault("location", "未知"); d.setdefault("thirst", "未知")
    d.setdefault("hunger", "未知"); d.setdefault("inventory", [])
    d.setdefault("inventory_count", len(d["inventory"]))
    d.setdefault("exits", []); d.setdefault("room_items", [])
    return d

def effect_of(goal, cmd):
    return llm(EFFECT_SYS, f"目标：{goal}\n动作：{cmd}", 0.2, 30).strip()[:12]

def judge(goal, cmd, before, after, delta):
    """效果判定走 effects.diff：只看状态有没有变。"""
    return effects.verdict(before, after, delta)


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
        kb = []
        if os.path.exists("/opt/qqbot/mud/knowledge.jsonl"):
            for line in open("/opt/qqbot/mud/knowledge.jsonl", encoding="utf-8"):
                try: kb.append(json.loads(line)["text"])
                except Exception: pass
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


def main(steps):
    world = jload(STATE, {})
    skills = Skills()
    for i in range(steps):
        if world.get("dead") and time.time() - world.get("dead_ts", 0) < 150:
            time.sleep(60)
            continue
        elif world.get("dead"):
            world["dead"] = False
            bus.push("mud", "revive", "应该已经投胎回来了")
        st, _ = observe()
        if st.get("location") in (None, "", "未知"):
            st["location"] = world.get("last_known_location") or "未知"
        else:
            world["last_known_location"] = st["location"]
        hn = st.get("hp_num") or {}
        st["status_words"] = gstatus.snapshot(hn)
        try:
            _k = worldmap.known(worldmap.load(), st.get("location") or "")
            st["untried_exits"] = _k.get("没试过的", [])
        except Exception:
            st["untried_exits"] = []
        REG.ctx.update({"skills": skills})
        REG.dispatch("on_observe", REG.ctx, st, world)
        drv = world.get("drives") or {}
        REG.dispatch("on_tick", REG.ctx, world, st)
        try:
            _hp = st.get("hp_num") or {}
            _idle = (_hp.get("food", 999) > 80 and _hp.get("water", 999) > 80
                     and (world.get("drives") or {}).get("好奇", 0) > 0.7)
            if _idle and len(world.get("log") or []) % 3 == 0:
                _try = actions.suggest()
                if _try:
                    world["try_cmd"] = _try
        except Exception:
            pass
        try:
            _aim_id = (world.get("aims") or [{}])[0].get("id", "")
            _want = {"food": ("ye guo", "guo"), "water": ()}.get(_aim_id, ())
            if _want:
                _room, _dirs = route.toward_room(st.get("location") or "", want_items=_want)
                world["route"] = (f"往{_room}走：{' → '.join(_dirs[:4])}" if _dirs else "")
            else:
                world["route"] = ""
        except Exception:
            world["route"] = ""
        world["drives"] = drv
        try:
            _m = worldmap.load()
            _m = worldmap.see_room(_m, st.get("location"), "", st.get("exits"), st.get("room_items"), st.get("npcs"))
            worldmap.save(_m)
        except Exception:
            pass
        hint = read_jq()
        if hint:
            knowledge.add("当前任务", hint, "jq")
        pending = ([{"id": 0, "text": hint, "status": "todo"}] if hint else []) + objectives.pending()
        world["objectives_pending"] = bool(pending)
        heard = " / ".join((m.get("text") or "")[:40] for m in bus.unread_qq(900)[-3:])

        try:
            # 有明确惦记的事、身体又没到难忍时，就去做那件事；否则由她自己决定这一刻
            if pending and max(drv.values()) < 0.7:
                task = {"type": "other", "desc": pending[0]["text"]}
                if world.get("subgoals"):
                    task["desc"] = world["subgoals"][0]
                ok, verdict, before = run_task(task, world, skills)
                what = task["desc"]
                if ok and world.get("subgoals"):
                    world["subgoals"].pop(0)
                elif not ok and not world.get("subgoals"):
                    try:
                        _subs = planner.decompose(task["desc"], before,
                                                  "；".join(k["text"] for k in knowledge.search(task["desc"])[:2]))
                        if _subs:
                            world["subgoals"] = _subs
                            bus.push("mud", "plan", f"拆解 {task['desc']} → " + " / ".join(_subs))
                    except Exception:
                        pass
            else:
                try:
                    _mm = worldmap.load()
                    _pathmem = worldmap.summary(_mm, st.get("location") or "")
                except Exception:
                    _pathmem = ""
                try:
                    _obj2 = objectives.pending()
                    _cands = attention.candidates(
                        st, world, bus.unread_qq(600), None,
                        objectives=_obj2, hp_status=st.get("status_words"))
                    world["attention"] = [{"想": n, "权重": round(sc, 2)} for n, sc, _ in _cands[:4]]
                except Exception:
                    world["attention"] = []
                try:
                    _hn2 = st.get("hp_num", {}) or {}
                    _need = []
                    if (_hn2.get("water") or 999) < 30: _need.append("装水 水源 河边 溪水")
                    if (_hn2.get("food") or 999) < 30: _need.append("找吃的 野果 食物")
                    if world.get("drives", {}).get("困", 0) > 0.8: _need.append("睡觉 客栈 厢房")
                    _q2 = " ".join([st.get("location") or "", world.get("body_blocked") or ""] + _need + ["商店 出门"])
                    world["kb_hints"] = [k["text"][:80] for k in knowledge.search(_q2)[:3]]
                except Exception:
                    world["kb_hints"] = []
                try:
                    _cands = []
                    _aims = world.get("aims") or []
                    if _aims: _cands.append({"kind": "aim", "text": "最要紧：" + _aims[0]["aim"]})
                    if world.get("last_out"): _cands.append({"kind": "recent", "text": "刚发生：" + world["last_out"][-160:], "ts": time.time()})
                    _cands.append({"kind": "affect", "text": "心情：" + affect.tone()})
                    for _k in (world.get("kb_hints") or [])[:3]:
                        _cands.append({"kind": "knowledge", "text": str(_k)[:80], "rel": 0.7})
                    try:
                        for _m in memories.recall(" ".join([st.get("location") or "", (_aims[0]["aim"] if _aims else "")]), k=3):
                            _cands.append({"kind": "memory", "text": _m["text"][:60], "ts": _m.get("ts")})
                    except Exception:
                        pass
                    world["wm"] = wm.assemble(_cands)
                except Exception:
                    world["wm"] = []
                d = mind.decide(st, world, drv,
                                 memory=(hint or "") + ("\n" + _pathmem if _pathmem else ""),
                                 recent=world.get("last_out", ""), heard=heard)
                world["think"] = d.get("think", "")
                act = d.get("action")
                what = d.get("think", "")[:40] or str(d.get("cmd", ""))[:30]
                if act == "say" and d.get("text"):
                    send_wait("say " + str(d["text"])[:80])
                    world["last_talk_ts"] = time.time()
                    ok, before = True, st
                elif act == "mud" and (d.get("plan") or d.get("cmd")):
                    _cmds = d.get("plan") or [d.get("cmd")]
                    _cmds = []
                    for _c in (d.get("plan") or [d.get("cmd")]):
                        _c = str(_c).strip()
                        if not _c: continue
                        _m = re.match(r"^(get|drink|eat|fill)\s+(.+)$", _c, re.I)
                        if _m: _c = _m.group(1).lower() + " " + _m.group(2).lower()
                        _cmds.append(_c)
                    _allowed = set(st.get("exits") or [])
                    _clean = []
                    for _c in _cmds:
                        _w = _c.split()[0].lower()
                        if _w in ("n","s","e","w","north","south","east","west","up","down","u","d") and _allowed:
                            _map = {"n":"north","s":"south","e":"east","w":"west","u":"up","d":"down"}
                            _full = _map.get(_w, _w)
                            if _full not in _allowed:
                                world["bad_dir"] = f"这间房没有 {_w} 这个方向，能走的是 {sorted(_allowed)}"
                                continue
                        _clean.append(_c)
                    _cmds = _clean[:3]
                    _allout = ""
                    for _o in _cmds:
                        _allout += send_wait(_o[:40])
                    before, _ = observe(full=True)
                    _room_now = before.get("room") or before.get("location")
                    ok = (_room_now != st.get("room", st.get("location"))) or (_cmds[0].split()[0] in _allout) \
                         or not re.search(r"什么？|你不能|没有这样", _allout)
                    what = " → ".join(_cmds)
                    # 统一记账：心智路径也要学技能、收知识（以前只在 run_task 里做）
                    try:
                        _unknown = "什么？" in (_allout or "") and not _allout.strip().startswith("什么？你")
                        for _c in _cmds:
                            actions.note(_c, (not _unknown) and bool(ok), _allout or "",
                                         st.get("changes") or {})
                            if _unknown:
                                world["unknown_cmd"] = f"游戏不认「{_c}」，先 help {_c.split()[0]} 看看，别硬试"
                            REG.dispatch("on_action", REG.ctx, {"cmd": _c, "goal": what[:24]},
                                         {"raw": _allout or ""}, st, _loc or "", ok)
                        knowledge.harvest(_allout or "", _loc or "")
                    except Exception:
                        pass
                else:
                    bus.push("mud", "idle", d.get("think", "")[:60])
                    ok, before = False, st
        except RuntimeError as _e:
            print("停止：", _e); break

        if ok and pending:
            for _o in objectives.pending():
                if _o["text"][:8] in what or what[:8] in _o["text"]:
                    objectives.close(_o["id"], "做完了")
        _loc = before.get("location") or before.get("room") or ""
        if _loc and _loc != "未知":
            rooms = world.setdefault("rooms", {})
            if _loc not in rooms:
                rooms[_loc] = {"exits": before.get("exits", []), "walked": []}
                world["last_new_room_ts"] = time.time()
            try:
                _known = worldmap.load().get("rooms", {})
            except Exception:
                _known = {}
            if _loc not in _known and _loc != "未知":
                world["last_new_room_ts"] = time.time()
        try:
            _prev = st.get("location") or ""
            if _prev and _loc and _prev != _loc:
                _dirs = [str(x).lower() for x in (locals().get("_cmds") or [])
                         if str(x).lower() in ("n","s","e","w","north","south","east","west","up","down","u","d")]
                if len(_dirs) == 1:
                    _m2 = worldmap.load(); worldmap.record_move(_m2, _prev, _dirs[0], _loc, True); worldmap.save(_m2)
        except Exception:
            pass
        try:
            world["last_out"] = (locals().get("_allout") or _all or "")[-400:]
        except Exception:
            pass
        try:
            _mf = gparse.money_flags(_all or "")
            if _mf.get("broke"):
                world["broke"] = True
                world.setdefault("facts_learned", []).append("买东西被告知穷光蛋（没钱）")
        except Exception:
            pass
        try:
            _shop = gparse.shop(_all or "")
            if _shop:
                world["shop"] = _shop
        except Exception:
            pass
        try:
            _hint = (world.get("kb_hints") or [None])[0]
            if _hint:
                _key = str(_hint)[:14]
                if ok:
                    knowledge.confirm(_key)
                elif re.search(r"什么？|没有|不能|不行", _all or ""):
                    knowledge.contradict(_key, (_all or "")[:40])
        except Exception:
            pass
        try:
            world["last_dir"] = (locals().get("_dirs") or [""])[0]
            REG.dispatch("on_action", REG.ctx, {"cmd": what}, {"raw": _all or ""}, before, _loc or "", ok)
        except Exception:
            pass
        bus.push("mud", "act", f"{what} -> {'ok' if ok else 'idle'}", _loc)
        try:
            if ok and what:
                memories.remember(f"在{before.get('location','')}：{what}", 0.4 if ok else 0.2)
        except Exception:
            pass
        if before.get("status_text"):
            world["last_status_text"] = before["status_text"]
        world["last_state"] = before
        _plan_now = locals().get("_cmds") or ([what] if what else [])
        _hist = world.setdefault("plan_hist", [])
        _hist.append(" ".join(_plan_now)); world["plan_hist"] = _hist[-4:]
        if len(_hist) >= 3 and len(set(_hist[-3:])) == 1:
            world["loop_warn"] = "你已经连续三次做同一件事，没有进展；换个地方或者换个办法"
        world["last_plan"] = _plan_now
        world["log"] = (world.get("log", []) + [{"t": datetime.datetime.now().strftime("%H:%M"),
                        "task": what, "ok": ok}])[-40:]
        jsave(STATE, world)
        d0 = world.get("drives", {})
        print(f"[{i}] {what[:36]} | ok={ok} | 需求 {d0}")
        open(BLOG, "a", encoding="utf-8").write(f"{datetime.datetime.now():%H:%M} {what} ok={ok} {d0}\n")


if __name__ == "__main__":
    if any(k in tail(220) for k in ("请输入密码", "英文名字", "Input 1 for GBK")):
        print("会话不在游戏内，先 boot")
        raise SystemExit(1)
    main(int(os.environ.get("STEPS", "3")))
