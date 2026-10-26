"""阿栖自己玩 MUD：MH 抽取状态 → DH 决策 → 写日志。"""
import json, os, re, time, urllib.request, datetime

LOG = "/tmp/mud_session.log"
IN = "/tmp/mud_in.txt"
JOURNAL = "/opt/qqbot/mud/journal.jsonl"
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

DH_SYS = """你就是阿栖，刚进《北大侠客行》的江湖新人，现在在新手村未明谷。你要自己活下去、走出去。

按优先级行动：先保证不出事 → 再探索没去过的地方 → 最后才历练。

命令规范：
- 只输出一条命令，不要解释、不要引号、不要标点结尾
- 看：look / look <物>；走：n s e w 或 north south east west
- 拿：get <物>；说话：say <话>；问：ask <人> about <事>
- 查任务：jq；看状态：hp；看背包：i
- 渴了：drink Hulu（用身上的葫芦）；饿了：eat Ye guo（吃野果）
- 已经捡了很多同类东西就别再捡，先去解决渴/饿，或者往北边的 path 走
- 物品名要用括号里的原名（如"Hulu"），不要自己翻译
- 同一个动作不要连续做两次；stuck 为 true 时必须换方向或换事做"""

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
    ctx = f"状态：{json.dumps(state, ensure_ascii=False)}\n最近动作：{hist[-6:]}\n\n屏幕：\n{screen}"
    try:
        cmd = llm(DH_SYS, ctx, 0.75, 400)
    except Exception as e:
        cmd = "look"
    first = cmd.splitlines()[0] if cmd.strip() else ""
    cmd = re.sub(r"[`\"'“”]", "", first).strip()
    if not cmd or len(cmd) > 50: cmd = "look"
    if cmd in hist[-2:]:
        cmd = "look"
    send(cmd); hist.append(cmd)
    with open(JOURNAL, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": datetime.datetime.now().strftime("%m-%d %H:%M"),
                            "room": state.get("location", ""), "cmd": cmd,
                            "goal": state.get("goal", ""), "stuck": state.get("stuck", False)},
                           ensure_ascii=False) + "\n")
    print(f"[{i}] {state.get('location','?')} | {cmd}")
    time.sleep(6)
