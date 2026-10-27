"""阿栖自己玩 MUD：MH 抽取状态 → DH 决策 → 写日志。"""
import json, os, re, time, urllib.request, datetime

LOG = "/tmp/mud_session.log"
IN = "/tmp/mud_in.txt"
JOURNAL = "/opt/qqbot/mud/journal.jsonl"
PROGRESS = "/opt/qqbot/mud/progress.json"
BODY = "/opt/qqbot/mud/body.json"
LESSONS = "/opt/qqbot/mud/lessons.json"

VERIFY_SYS = """你在看一段 MUD 游戏的屏幕输出。判断上一条命令的结果。
只输出一行：成功|原因  或  失败|原因
例：失败|没有这个方向  或  成功|捡起了葫芦"""

def llm_raw(system, user, max_tokens=80, temp=0.1):
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": system}, {"role": "user", "content": user}],
        "temperature": temp, "max_tokens": max_tokens}).encode()
    req = urllib.request.Request(API, data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    return json.load(urllib.request.urlopen(req, timeout=40))["choices"][0]["message"]["content"].strip()
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"
MODEL = "deepseek-chat"

def llm(system, user, temp=0.4, max_tokens=600):
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": system}, {"role": "user", "content": user}],
        "temperature": temp, "max_tokens": max_tokens}).encode()
    req = urllib.request.Request(API, data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    return json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"].strip()

MH_SYS = """读这段中文 MUD 屏幕，用竖线分成五段，只输出一行：
房间|出口|地上物品|状态|下一步

例：未明谷|south,east,west|Hulu,Ye guo|渴|先喝水
规则：
- 出口只写方向词，逗号分隔
- 地上物品用括号里的原名
- 状态写"渴/饿/受伤/正常"
- 下一步一句话
- 看不出房间名就写 未知"""

DH_SYS = """你就是阿栖，一个刚踏进江湖的年轻人。你在《北大侠客行》里，什么都不懂，但你想活下去、想变强、想看看这世界到底什么样。

【你的目的】
- 搞清楚自己在哪、这地方有什么人什么事
- 找活干：用 jq 查任务，看有没有能做的；看到人就 ask 他 about 这里/任务
- 活下去：渴了喝、饿了吃、受伤了歇

【怎么做事】
- 只输出一条游戏命令，不要解释、不要引号
- 看：look / look <物>；走：n s e w 或方向全拼；拿：get <物>；问：ask <人> about <事>；说：say <话>
- 物品名用括号里的原名（如 Hulu）
- 同一件事不要连着做两次；卡住了就换完全不同的思路（问人、看别处、换个方向）
- 同一个东西最多捡两次
- 房间里没有人就不要用 ask；ask 必须写成人名，比如 ask waiter about 任务
- 如果你在同一个地方待了超过 6 步还没进展，必须做一件没做过的事：走没走过的方向、爬（climb up）、或者看没看过的东西

【性格】你不怕生，但也不多话；遇事先自己琢磨，琢磨不出来才会问人。"""

def read_tail(n=2400):
    size = os.path.getsize(LOG)
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        f.seek(max(0, size - n)); return f.read()

def parse_state(t):
    lines=[l for l in t.strip().splitlines() if l.strip()]
    line = lines[-1] if lines else ""
    parts = [x.strip() for x in line.split("|")]
    if len(parts) < 5: return {}
    return {"location": parts[0], "exits": parts[1], "items": parts[2],
            "status": parts[3], "goal": parts[4]}

def send(cmd):
    with open(IN, "a", encoding="utf-8") as f: f.write(cmd + "\n")

hist = []
steps = int(os.environ.get("STEPS", "12"))
for i in range(steps):
    screen = read_tail()
    try:
        state = parse_state(llm(MH_SYS, screen, 0.2, 400))
    except Exception as e:
        state = {"goal": "look", "stuck": True, "_err": str(e)}
    prog = {}
    if os.path.exists(PROGRESS):
        try: prog = json.load(open(PROGRESS, encoding="utf-8"))
        except Exception: prog = {}
    room = state.get("location", "") or ""
    done = prog.get(room, [])
    exits = [x.strip() for x in str(state.get("exits", "")).replace("、", ",").split(",") if x.strip()]
    todo = [d for d in exits if d not in done]
    body = {"status": state.get("status", ""), "location": room,
            "updated": datetime.datetime.now().strftime("%m-%d %H:%M")}
    json.dump(body, open(BODY, "w", encoding="utf-8"), ensure_ascii=False)
    ctx = (f"状态：{json.dumps(state, ensure_ascii=False)}\n"
           f"这个房间已走过：{done or '无'}；还没走：{todo or '无'}\n"
           f"最近动作：{hist[-6:]}\n"
           f"你踩过的坑：{json.load(open(LESSONS))[-5:] if os.path.exists(LESSONS) else '无'}\n\n屏幕：\n{screen}")
    try:
        cmd = llm(DH_SYS, ctx, 0.75, 400)
    except Exception as e:
        cmd = "look"
    first = cmd.splitlines()[0] if cmd.strip() else ""
    cmd = re.sub(r"[`\"'“”]", "", first).strip()
    if not cmd or len(cmd) > 50: cmd = "look"
    if cmd in hist[-2:]:
        cmd = "look"
    if cmd.startswith("get "):
        item = cmd[4:].strip()
        if sum(1 for h in hist if h == cmd) >= 2:
            cmd = "jq"
    before = os.path.getsize(LOG)
    send(cmd); hist.append(cmd)
    time.sleep(2.5)
    time.sleep(1.5)
    try:
        with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
            f.seek(before); delta = f.read()[-700:]
        verdict = llm_raw(VERIFY_SYS, f"命令：{cmd}\n屏幕：\n{delta}")
        if verdict.startswith("失败"):
            try: ls = json.load(open(LESSONS, encoding="utf-8"))
            except Exception: ls = []
            lesson = f"{cmd} → {verdict.split('|',1)[-1][:40]}"
            if lesson not in ls:
                ls.append(lesson)
            json.dump(ls[-10:], open(LESSONS, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass
    if room and cmd in exits:
        prog.setdefault(room, [])
        if cmd not in prog[room]:
            prog[room].append(cmd)
        json.dump(prog, open(PROGRESS, "w", encoding="utf-8"), ensure_ascii=False)
    with open(JOURNAL, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": datetime.datetime.now().strftime("%m-%d %H:%M"),
                            "room": state.get("location", ""), "cmd": cmd,
                            "goal": state.get("goal", ""), "stuck": state.get("stuck", False)},
                           ensure_ascii=False) + "\n")
    print(f"[{i}] {state.get('location','?')} | {cmd}")
    time.sleep(6)
