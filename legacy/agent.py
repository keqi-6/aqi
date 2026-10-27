"""让阿栖自己玩：读取 MUD 屏幕，调用 LLM 决定下一步，写入输入队列。"""
import json, os, re, time, urllib.request

LOG = "/tmp/mud_session.log"
IN = "/tmp/mud_in.txt"
TRACE = "/tmp/mud_agent.log"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG.get("provider_sources", [])}
_k = SRC["deepseek_source"]["key"]
KEY = _k[0] if isinstance(_k, list) else _k
API = SRC["deepseek_source"].get("api_base") or "https://api.deepseek.com/v1"
MODEL = "deepseek-flash"

SYSTEM = """你就是阿栖，正在玩文字 MUD《北大侠客行》，刚建号进了新手村（未明谷）。

规则：
- 只输出一条要输入给游戏的中文或英文命令，不要解释，不要引号，不要代码块
- 常用命令：look（看）、n/s/e/w（走）、ask <人> about <事>、say <话>、get <物>、i（背包）、hp（状态）、score（属性）、help（帮助）、jq（查任务）
- 你不知道路就 look，看到出口再走
- 你在新手村，先搞清楚这里有什么人、该做什么
- 像一个刚进江湖的人那样好奇、谨慎，不要乱杀 NPC"""

def read_tail(n=2000):
    if not os.path.exists(LOG): return ""
    size = os.path.getsize(LOG)
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        f.seek(max(0, size - n)); return f.read()

HIST = []

def ask(screen):
    hist = "、".join(HIST[-8:]) if HIST else "（还没做过什么）"
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "你最近做过：" + hist + "\n\n当前屏幕：\n" + screen +
         "\n\n下一条命令（不要重复刚才做过的）："}
    ], "temperature": 0.85, "max_tokens": 40}).encode()
    req = urllib.request.Request(API.rstrip("/") + "/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    d = json.load(urllib.request.urlopen(req, timeout=60))
    out = d["choices"][0]["message"]["content"].strip()
    return out

def san(cmd):
    cmd = cmd.splitlines()[0] if cmd.strip() else "look"
    cmd = re.sub(r"[`\"'“”‘’]", "", cmd).strip()
    cmd = re.sub(r"^(命令|输入)[:：]\s*", "", cmd)
    if not cmd or len(cmd) > 40: return "look"
    if re.search(r"[。！？]$", cmd) and len(cmd) > 12:
        # 像散文而不是命令，退回观察
        return "look"
    return cmd

open(TRACE, "w", encoding="utf-8").close()
with open(IN, "a", encoding="utf-8") as f: f.write("look\n")
time.sleep(4)
STEPS = int(os.environ.get("STEPS", "18"))
for i in range(STEPS):
    time.sleep(5)
    screen = read_tail()
    if not screen.strip():
        continue
    try:
        raw = ask(screen)
    except Exception as e:
        with open(TRACE, "a", encoding="utf-8") as f: f.write(f"[{i}] LLM错误 {e}\n")
        time.sleep(5); continue
    cmd = san(raw)
    if HIST and cmd == HIST[-1]:
        try:
            raw2 = ask(screen + "\n（上一次你输入的 " + cmd + " 没有带来变化，换一件事做）")
            cmd = san(raw2)
        except Exception:
            pass
        if cmd == HIST[-1]:
            cmd = "look river" if cmd != "look river" else "look path"
    HIST.append(cmd)
    with open(IN, "a", encoding="utf-8") as f:
        f.write(cmd + "\n")
    with open(TRACE, "a", encoding="utf-8") as f:
        f.write(f"[{i}] {cmd}   (原始: {raw[:40]!r})\n")
