"""阿栖 v4：模型读状态 → 动作 → 模型判断因果 → 学习「动作→效果」技能表。

不再用正则判断成功；所有状态判断与因果推理都交给模型，
程序只负责持久化和检索。
"""
import json, os, re, sys, time, urllib.request, datetime
sys.path.insert(0, "/opt/qqbot/mud")
import knowledge

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
STATE = "/opt/qqbot/mud/world.json"; SKILLS = "/opt/qqbot/mud/skills.json"
BLOG = "/tmp/brain.log"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"
MODEL = "deepseek-chat"

def llm(sys, user, temp=0.3, mx=500):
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
def tail(n=2400):
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        s = os.path.getsize(LOG); f.seek(max(0, s - n)); return f.read()
def mark(): return os.path.getsize(LOG)
def since(p):
    with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
        f.seek(p); return f.read()[-900:]
def send(c): open(IN, "a", encoding="utf-8").write(c + "\n")

def send_wait(cmd, timeout=12):
    """发命令并等提示符 '>' 出现，确保拿到完整一帧。"""
    pos = mark(); send(cmd)
    end = time.time() + timeout
    buf = ""
    while time.time() < end:
        time.sleep(0.45)
        buf = since(pos)
        if re.search(r"\n>\s*$", buf.rstrip() + "\n"):
            break
    return buf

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

ACT_SYS = """给出一条 MUD 命令。
输出 JSON：{"plan":["命令"]}
命令：look / 方向(n s e w) / get <英文名> / fill <容器> / drink <容器> / eat <食物> / ask <人> about <事> / jq
如果给了「学过的经验」，优先照它做。
「这些做法已经失败过」里的命令绝对不要再用，必须换一种做法（比如先找容器、先装水）。"""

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

def parse_inv(text):
    """从背包框里硬解析物品：中文名(英文ID)×数量"""
    got = []
    for cn, en, cnt in re.findall(r"([\u4e00-\u9fa5]{1,6})\(([A-Za-z][A-Za-z ]{1,16})\)(?:×\s*(\d+))?", text):
        en = en.strip()
        if en and en not in got:
            got.append(en)
    return got

def observe():
    """环境 + 背包 + 属性 → 结构化状态。背包/属性单独成段，避免被边框淹没。"""
    env = send_wait("look")
    inv_score = snap()
    raw = "[环境]\n" + env + "\n" + inv_score
    st = read_state(raw)
    hp = parse_hp(raw.split("[状态]")[-1])
    if hp:
        st["hp_num"] = hp
        if hp.get("water") is not None: st["thirst"] = "渴" if hp["water"] < 5 else "不渴"
        if hp.get("food") is not None: st["hunger"] = "饿" if hp["food"] < 5 else "不饿"
    inv_sec = raw.split("[背包]")[-1].split("[状态]")[0]
    inv = parse_inv(inv_sec)
    if inv:
        st["inventory"] = inv
        st["inventory_count"] = len(inv)
    return st, raw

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
    bn, an = before.get("hp_num", {}), after.get("hp_num", {})
    key = None
    if "进食" in goal: key = "food"
    elif "补水" in goal: key = "water"
    if key and bn.get(key) is not None and an.get(key) is not None:
        if an[key] > bn[key]:
            return {"success": True, "effect": goal, "evidence": f"{key} {bn[key]}→{an[key]}", "critique": ""}
        return {"success": False, "effect": goal,
                "evidence": f"{key} 没有增加（{bn[key]}→{an[key]}）",
                "critique": "先确认身上真的有这个物品，或者换个来源"}
    out = llm(JUDGE_SYS, json.dumps({
        "目标": goal, "动作": cmd, "动作前": before, "动作后": after,
        "屏幕变化": delta[-500:]}, ensure_ascii=False), 0.2, 300)
    m = re.search(r"\{.*\}", out, re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    if "success" not in d: d = {"success": False, "effect": "无", "evidence": "判断失败"}
    return d

class Skills:
    def __init__(self): self.d = jload(SKILLS, {})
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

def main(steps):
    world = jload(STATE, {})
    skills = Skills()
    before, _ = observe()
    for i in range(steps):
        screen = tail()
        world["last_state"] = before
        world["rooms"] = world.get("rooms", {})
        room = before.get("location", "未知")
        if room != "未知":
            rd = world["rooms"].setdefault(room, {"exits": [], "items": [], "walked": []})
            rd["exits"] = list(dict.fromkeys(rd.get("exits", []) + before.get("exits", [])))[:10]
            rd["items"] = list(dict.fromkeys(rd.get("items", []) + before.get("room_items", [])))[:10]

        # 目标：生存优先，其次探索
        hn = before.get("hp_num", {})
        w = hn.get("water"); f = hn.get("food")
        if w is not None and w < 5:
            goal, effect = f"补水（current {w}）", "补水"
            plan_override = ["fill hulu", "drink hulu"]
        elif f is not None and f < 5:
            goal, effect = f"进食（current {f}）", "进食"
            plan_override = ["get ye guo", "eat ye guo"]
        else:
            plan_override = None
            unvisited = [d for d in before.get("exits", []) if d not in world["rooms"][room].get("walked", [])]
            goal, effect = (f"往{unvisited[0]}走，看看新地方", "移动") if unvisited else ("四处看看有什么可做的", "探索")

        learned = skills.best(effect)
        kb = []
        if os.path.exists("/opt/qqbot/mud/knowledge.jsonl"):
            for line in open("/opt/qqbot/mud/knowledge.jsonl", encoding="utf-8"):
                try: kb.append(json.loads(line)["text"])
                except Exception: pass
        fails = [f"{a} 失败{r.get('fail',0)}次" for a, r in skills.d.items() if r.get("fail", 0) >= 2]
        ctx = {"目标": goal, "状态": before, "学过的经验": learned,
               "已知规则": kb[:8], "这些做法已经失败过，不要再试": fails[:5],
               "上次失败的原因": [c for c in world.get("critiques", []) if c][-3:]}
        out = llm(ACT_SYS, json.dumps(ctx, ensure_ascii=False), 0.4, 250)
        m = re.search(r"\{.*\}", out, re.S)
        try: plan = json.loads(m.group(0)).get("plan", ["look"]) if m else ["look"]
        except Exception: plan = ["look"]
        if learned and not kb: plan = [learned]
        plan = plan_override or plan
        cmd = str(plan[0]).strip() or "look"
        m2 = re.match(r"^(get|drink|eat|fill)\s+(.+)$", cmd, re.I)
        if m2:  # 物品 ID 必须小写，游戏区分大小写
            cmd = m2.group(1).lower() + " " + m2.group(2).lower()

        transcript = []
        for c in plan[:3]:
            c = str(c).strip()
            if not c: continue
            m2 = re.match(r"^(get|drink|eat|fill)\s+(.+)$", c, re.I)
            if m2: c = m2.group(1).lower() + " " + m2.group(2).lower()
            out = send_wait(c)
            transcript.append({"cmd": c, "out": out[-200:]})

        after, _ = observe()
        joined = "\n".join(t["out"] for t in transcript)
        planstr = " / ".join(t["cmd"] for t in transcript)
        verdict = judge(goal, planstr, before, after, joined)
        world["critiques"] = (world.get("critiques", []) + [verdict.get("critique", "")])[-6:]
        eff = verdict.get("effect") or effect
        for t in transcript:
            skills.record(t["cmd"], eff, bool(verdict.get("success")))
        knowledge.harvest(joined, room)
        for t in transcript:
            if any(d == t["cmd"] for d in before.get("exits", [])):
                world["rooms"].setdefault(room, {}).setdefault("walked", []).append(t["cmd"])
        world["log"] = (world.get("log", []) + [{"t": datetime.datetime.now().strftime("%H:%M"),
                        "goal": goal, "cmd": planstr,
                        "ok": verdict.get("success"), "why": verdict.get("evidence", "")[:40]}])[-40:]
        world["last_state"] = after
        jsave(STATE, world)
        before = after
        line = f"{datetime.datetime.now():%H:%M} [{before.get('thirst')}/{before.get('hunger')}] {goal} → {planstr} | {verdict.get('success')} {eff}"
        open(BLOG, "a", encoding="utf-8").write(line + "\n")
        print(f"[{i}] {line}")

if __name__ == "__main__":
    if any(k in tail(220) for k in ("请输入密码", "英文名字", "Input 1 for GBK")):
        print("会话不在游戏内，先 boot"); raise SystemExit(1)
    main(int(os.environ.get("STEPS", "5")))
