"""阿栖的 MUD 大脑 v3 —— 按 Voyager / Cradle 的结构实现。

核心循环（对齐 Voyager.learn）：
    task = curriculum(world, skills)          # 带上下文的课程
    for attempt in range(3):                  # 同一任务内带错误反馈重试
        plan = action_agent(task, skills, feedback)
        ok, evidence = execute_and_verify(plan, task.verify)
        if ok: skills.add(task, plan); break
        feedback.append(evidence)             # 错误喂回下一次
    else: world.abandon(task, why)
"""
import json, os, re, sys, time, urllib.request, datetime
sys.path.insert(0, "/opt/qqbot/mud")
import knowledge

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
WORLD = "/opt/qqbot/mud/world.json"; SKILLS = "/opt/qqbot/mud/skills.json"
BLOG = "/tmp/brain.log"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"
MODEL = "deepseek-chat"

def llm(sys, user, temp=0.4, mx=400):
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": sys}, {"role": "user", "content": user}],
        "temperature": temp, "max_tokens": mx}).encode()
    req = urllib.request.Request(API, data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    return json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"].strip()

def jload(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
def jsave(p, o): json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def tail(n=2600):
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        size = os.path.getsize(LOG); f.seek(max(0, size - n)); return f.read()
def mark(): return os.path.getsize(LOG)
def since(p):
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        f.seek(p); return f.read()[-900:]
def send(c): open(IN, "a", encoding="utf-8").write(c + "\n")

# ---------- 解析（硬规则，不靠模型） ----------
def parse(text):
    room = ""
    for l in text.splitlines():
        m = re.match(r"^([^\s\-]{2,12})\s-\s*$", l.strip())
        if m: room = m.group(1)
    m = re.search(r"方向有\s*([^\n。]+)", text)
    exits = re.findall(r"(?:north|south|east|west|up|down|n|s|e|w|u|d)", m.group(1)) if m else []
    items = list(dict.fromkeys(re.findall(r"\(([A-Za-z][A-Za-z ]{1,18})\)", text)))
    st = "正常"
    for k in ("渴", "饿", "受伤", "中毒"):
        if k in text: st = k; break
    moved = "你往" in text or "你走进" in text or "来到" in text
    return {"room": room, "exits": exits, "items": items, "status": st, "moved": moved,
            "got": "捡起" in text or "拿到" in text, "ate": "吃" in text, "drank": "喝" in text}

# ---------- 技能库 ----------
class SkillLib:
    def __init__(self): self.items = jload(SKILLS, [])
    def retrieve(self, desc, k=3):
        if not self.items: return []
        words = set(re.findall(r"[\w\u4e00-\u9fa5]+", desc))
        scored = []
        for s in self.items:
            sw = set(re.findall(r"[\w\u4e00-\u9fa5]+", s["desc"]))
            scored.append((len(words & sw), s))
        scored.sort(key=lambda x: -x[0])
        return [s for n, s in scored if n > 0][:k]
    def add(self, task, steps):
        for s in self.items:
            if s["desc"][:20] == task["desc"][:20]:
                s["steps"] = steps; s["hits"] = s.get("hits", 0) + 1
                jsave(SKILLS, self.items); return
        self.items.append({"desc": task["desc"], "steps": steps, "hits": 1})
        jsave(SKILLS, self.items[-30:])

# ---------- 验证器 ----------
def verify(task, before, after, delta):
    t = task.get("type")
    fresh = parse(delta)          # 只看新输出，避免历史里的旧状态
    if t == "explore":  return (after["room"] and after["room"] != before["room"]) or after["moved"], "房间没有变化"
    if t == "survive":
        if not delta.strip(): return False, "没有输出"
        if re.search(r"一滴也不剩|是空的|没有地方可以装水|不能|什么？", delta): return False, "容器空或此处无水源"
        if re.search(r"咕噜噜|不渴|解渴|饱了", delta): return True, ""
        return False, f"没有饮水成功的提示，状态仍是{before['status']}"
    if t == "take":     return after["got"], "没有捡到"
    return not re.search(r"什么？|附近没有|你不能|听不懂", delta), "命令无效果"

# ---------- 课程 ----------
CURRICULUM = """你在中文 MUD《北大侠客行》里，是个刚入江湖的人。
根据世界模型和已有技能，提出下一个任务。要求任务可验证、当步可执行。
输出 JSON：
{"type":"explore|survive|take|other","desc":"一句人话任务","target":"方向或物品英文名",
 "verify":"怎么算完成，一句话"}
优先级：身体状态异常（渴/饿）> 探索没去过的方向 > 其他。
已有技能可复用，不要重复已经完成过的事。"""

ACTION = """给出一条或两条 MUD 命令完成这个任务。
如果「已知规则」里有相关的游戏说明，严格照它做。
输出 JSON：{"plan":["命令"]}
可用命令：look / 方向(n s e w north south east west) / get <英文名> / drink <英文名> /
eat <英文名> / ask <人名> about <事> / say <话> / jq。
物品名只用英文原名（Hulu、Ye guo）。若给了失败反馈，必须换一种做法，不要重复失败的命令。"""

def curriculum(world, skills):
    here = world.get("rooms", {}).get(world.get("room", ""), {})
    ctx = {"位置": world.get("room"), "状态": world.get("status"),
           "出口": here.get("exits", []), "走过": here.get("walked", []),
           "物品": here.get("items", []), "失败过": [f["cmd"] for f in world.get("failures", [])[-5:]],
           "已有技能": [s["desc"] for s in skills.items[-5:]]}
    out = llm(CURRICULUM, json.dumps(ctx, ensure_ascii=False), 0.7, 350)
    m = re.search(r"\{.*\}", out, re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    if not d.get("desc"):
        d = {"type": "explore", "desc": "往没走过的方向走", "target": "west", "verify": "换了房间"}
    return d

def action(task, skills, feedback, room=""):
    known = [{"desc": s["desc"], "steps": s["steps"]} for s in skills.retrieve(task["desc"])]
    kb = [r["text"] for r in knowledge.search(task.get("desc", "") + " " + room + " " + task.get("target", ""))]
    ctx = {"任务": task, "可用技能": known, "已知规则": kb, "失败反馈": feedback[-3:]}
    out = llm(ACTION, json.dumps(ctx, ensure_ascii=False), 0.4, 250)
    m = re.search(r"\{.*\}", out, re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    return [str(x).strip() for x in (d.get("plan") or ["look"])][:2]

# ---------- 主循环 ----------
def run(steps):
    world = jload(WORLD, {"rooms": {}, "failures": []})
    skills = SkillLib()
    for i in range(steps):
        before = parse(tail())
        if before["status"] in ("渴", "饿", "受伤", "中毒"):
            task = {"type": "survive", "desc": f"解决{before['status']}",
                    "target": "Hulu" if before["status"] == "渴" else "Ye guo", "verify": "状态恢复正常"}
        else:
            task = curriculum(world, skills)

        feedback, done = [], False
        for attempt in range(3):
            plan = action(task, skills, feedback, before.get("room", ""))
            if task["type"] == "explore" and task.get("target") and attempt == 0 and not feedback:
                plan = [task["target"]]          # 探索直接映射，不让模型改写
            per_step = []
            for cmd in plan:
                pos = mark(); send(cmd); time.sleep(3.2)
                delta = since(pos)
                knowledge.harvest(delta, before.get("room", ""))
                after = parse(tail())
                after["status"] = parse(delta)["status"] if parse(delta)["status"] != "正常" else after["status"]
                ok, why = verify(task, before, after, delta)
                per_step.append({"cmd": cmd, "ok": ok})
                # 更新世界
                room = after["room"] or world.get("room") or "未知"
                world["room"] = room if room != "未知" else world.get("room", "未知")
                rd = world["rooms"].setdefault(world["room"], {"exits": [], "items": [], "walked": []})
                rd["exits"] = list(dict.fromkeys(rd.get("exits", []) + after["exits"]))[:10]
                rd["items"] = list(dict.fromkeys(rd.get("items", []) + after["items"]))[:10]
                if cmd in after["exits"] and cmd not in rd.setdefault("walked", []): rd["walked"].append(cmd)
                if after["got"]:
                    rd["items"] = [x for x in rd["items"] if x.lower() != cmd.split(" ")[-1].lower()]
                if ok: done = True; break
                feedback.append(f"{cmd} 失败：{why}")
                world.setdefault("failures", []).append({"cmd": cmd, "why": why})
                world["failures"] = world["failures"][-12:]
            if done:
                skills.add(task, [p["cmd"] for p in per_step if p["ok"]])
                break
            if attempt == 1:
                # 学习：向游戏求援，把回答入库
                pos = mark(); send("jq")
                time.sleep(3.2)
                help_out = since(pos)
                knowledge.add(f"{before.get('room','')}·jq", help_out, "jq")
                open(BLOG, "a", encoding="utf-8").write(f"  [学习] jq → {help_out.strip()[:80]}\n")
        world["status"] = before["status"]
        jsave(WORLD, world)
        line = (f"{datetime.datetime.now():%H:%M} [{before['status']}] 任务={task['desc']} "
                f"成功={done} 技能数={len(skills.items)}")
        open(BLOG, "a", encoding="utf-8").write(line + "\n")
        print(f"[{i}] {line}")
        if done: time.sleep(1)

if __name__ == "__main__":
    screen = tail(600)
    if any(k in screen for k in ("请输入密码", "英文名字", "Input 1 for GBK")):
        print("MUD 会话不在游戏里（登录流程中），先跑 boot.sh")
        raise SystemExit(1)
    run(int(os.environ.get("STEPS", "6")))
