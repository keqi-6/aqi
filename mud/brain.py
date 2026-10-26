"""阿栖的 MUD 大脑 v2：硬解析 + 价值课程 + 状态变化验证。"""
import json, os, re, time, urllib.request, datetime

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
WORLD = "/opt/qqbot/mud/world.json"; BLOG = "/tmp/brain.log"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"
MODEL = "deepseek-chat"

DIRS = {"north": "n", "south": "s", "east": "e", "west": "w", "up": "u", "down": "d"}
DIR_WORDS = r"(?:north|south|east|west|up|down|n|s|e|w|u|d)"

def llm(system, user, temp=0.5, max_tokens=400):
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": system}, {"role": "user", "content": user}],
        "temperature": temp, "max_tokens": max_tokens}).encode()
    req = urllib.request.Request(API, data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    return json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"].strip()

def jload(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

def jsave(p, o): json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def tail(n=2600):
    size = os.path.getsize(LOG)
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        f.seek(max(0, size - n)); return f.read()

def mark(): return os.path.getsize(LOG)

def since(pos):
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        f.seek(pos); return f.read()[-900:]

def send(cmd):
    with open(IN, "a", encoding="utf-8") as f: f.write(cmd + "\n")

def parse_screen(text):
    """纯正则解析，不依赖模型。"""
    lines = [l.rstrip() for l in text.splitlines()]
    room = ""
    for l in lines:
        m = re.match(r"^([^\s\-]{2,12})\s-\s*$", l.strip())
        if m:
            room = m.group(1)
    if not room:
        m = re.search(r"^([^\s\-]{2,12})\s-\s", text, re.M)
        if m: room = m.group(1)
    exits = []
    m = re.search(r"方向有\s*([^\n。]+)", text)
    if m:
        exits = re.findall(DIR_WORDS, m.group(1))
    items, npcs = [], []
    for l in lines:
        for name in re.findall(r"\(([A-Za-z][A-Za-z ]{1,20})\)", l):
            name = name.strip()
            if re.match(r"^\d+[A-Za-z]?$", name): continue
            if re.search(r"[二三四五六七八九十几]个|[一二两]枚", l):
                if name not in items: items.append(name)
            else:
                if name not in npcs: npcs.append(name)
    status = "正常"
    for k in ("渴", "饿", "受伤", "中毒", "晕"):
        if k in text: status = k
    return {"room": room, "exits": exits, "items": items, "npcs": npcs, "status": status}

OBS_NOTE = "（解析由程序完成，你只回答语义判断）"

REFLECT_SYS = """判断这个动作有没有改变什么。给你命令和命令之后的屏幕变化。
只输出 JSON：{"changed":true/false,"why":"一句话"}"""

CURRICULUM_SYS = """你在中文 MUD《北大侠客行》里，刚入江湖。根据世界模型提出下一个子目标。

评分规则（重要）：
- 探索型目标（去没去过的方向、找出口、见新地方）= 高分
- 生存型（渴了喝、饿了吃）= 中等
- 收集型（捡东西）= 低分，只有在前面都没有可做时才选
- 明显做不到的（没有人却要 ask）= 0 分

输出 JSON：{"type":"explore|survive|quest|talk","target":"方向词或物品英文名或NPC名","goal":"一句人话","why":"为什么"}"""

ACT_SYS = """给出一条 MUD 命令。输出 JSON：{"plan":["命令"]}
规则：看=look，走=n/s/e/w，拿=get <英文名>，喝=drink <英文名>，吃=eat <英文名>。
物品名只能用英文原名（如 Hulu）。不重复已经失败过的动作。"""

def curriculum(world):
    rooms = world.get("rooms", {})
    here = rooms.get(world.get("room", ""), {})
    ctx = {"位置": world.get("room"), "这里的出口": here.get("exits", []),
           "走过的出口": here.get("walked", []), "状态": world.get("status"),
           "已探索房间数": len([r for r in rooms if r != "未知"]),
           "失败过": [f["cmd"] for f in world.get("failures", [])[-5:]],
           "教训": world.get("lessons", [])[-4:]}
    g = llm(CURRICULUM_SYS, json.dumps(ctx, ensure_ascii=False), 0.8, 300)
    m = re.search(r"\{.*\}", g, re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    if not d.get("goal"):
        d = {"type": "explore", "target": "west", "goal": "往西走看看", "why": "不知道做什么"}
    return d

def act(world, goal):
    p = llm(ACT_SYS, json.dumps({
        "目标": goal, "房间": world.get("room"),
        "可见": world.get("rooms", {}).get(world.get("room", ""), {}),
        "状态": world.get("status"), "失败过": [f["cmd"] for f in world.get("failures", [])[-5:]]},
        ensure_ascii=False), 0.5, 200)
    m = re.search(r"\{.*\}", p, re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    return [str(x).strip() for x in (d.get("plan") or ["look"])][:2]

def step(world):
    before = parse_screen(tail())

    # 目标
    if before.get("status") in ("渴", "饿", "受伤", "中毒"):
        world["goal_obj"] = {"type": "survive", "target": "", "goal": "先解决身体状态", "why": "走不动了"}
    if not world.get("goal_obj"):
        world["goal_obj"] = curriculum(world)
    g = world["goal_obj"]
    if g["type"] == "explore":
        plan = [g.get("target") or "look"]
    elif g["type"] == "survive":
        st = world.get("status", "")
        here_items = [x.lower() for x in world.get("rooms", {}).get(world.get("room", ""), {}).get("items", [])]
        if st == "渴":
            plan = ["get Hulu", "fill Hulu", "drink Hulu"] if "hulu" in here_items else ["drink Hulu"]
        elif st == "饿":
            plan = ["get Ye guo", "eat Ye guo"] if "ye guo" in here_items else ["eat Ye guo"]
        elif st in ("受伤", "中毒"):
            plan = ["jq"]
        else:
            plan = ["jq"]
    else:
        plan = act(world, g.get("goal", ""))
    goal = g.get("goal", "")
    results = []
    for cmd in plan:
        if not cmd: continue
        pos = mark(); send(cmd); time.sleep(3.2)
        delta = since(pos)
        after = parse_screen(tail())
        changed = (after.get("room") and after["room"] != before.get("room")) or \
                  (set(after.get("items", [])) != set(before.get("items", []))) or \
                  (after.get("status") != before.get("status"))
        ok = bool(changed) or not re.search(r"什么？|附近没有|你不能|不能这样|听不懂", delta)
        results.append({"cmd": cmd, "ok": ok})

        # 更新世界
        room = after.get("room") or world.get("room") or "未知"
        if room != "未知":
            world["room"] = room
        rd = world.setdefault("rooms", {}).setdefault(room, {"exits": [], "items": [], "npcs": [], "walked": []})
        for k in ("exits", "items", "npcs"):
            rd[k] = list(dict.fromkeys(rd.get(k, []) + (after.get(k) or [])))[:12]
        if cmd in [d for d in rd.get("exits", [])] or cmd in DIRS:
            rd.setdefault("walked", [])
            if cmd not in rd["walked"]: rd["walked"].append(cmd)
            world["goal_obj"] = None
            world["goal_tries"] = 0
            break
        if cmd.startswith(("get ", "drink ", "eat ")) and ok:
            item = cmd.split(" ", 1)[1].strip()
            rd["items"] = [x for x in rd.get("items", []) if x.lower() != item.lower()]
            world["goal_obj"] = None
            world["goal_tries"] = 0
            break
        if not ok:
            world.setdefault("failures", []).append({"cmd": cmd, "why": delta.strip().splitlines()[-1][:30] if delta.strip() else ""})
            world["failures"] = world["failures"][-12:]
            world["goal_tries"] = world.get("goal_tries", 0) + 1
            if world["goal_tries"] >= 2:
                world["goal_obj"] = None; world["goal_tries"] = 0
            break

    world["status"] = before.get("status")
    jsave(WORLD, world)
    with open(BLOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now():%H:%M} 房={world.get('room')} 目标={goal} 计划={plan} 结果={results}\n")
    return world

if __name__ == "__main__":
    w = jload(WORLD, {"rooms": {}, "failures": [], "lessons": []})
    for i in range(int(os.environ.get("STEPS", "6"))):
        w = step(w)
        print(f"[{i}] {w.get('room')} | 目标={w.get('goal')} | 状态={w.get('status')} | 房间数={len(w.get('rooms',{}))}")
