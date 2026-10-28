"""CLI raw → 结构化 Observation。只解析回显，不推断旧状态。"""
import re

DIRS = "northeast|northwest|southeast|southwest|north|south|east|west|up|down|ne|nw|se|sw|n|s|e|w|u|d"

def dispatch(cmd, raw):
    c = str(cmd or "").strip().lower()
    if c == "look": return look(raw)
    if c == "hp": return hp(raw)
    if c == "hpbrief": return hpbrief(raw)
    if c == "i": return inventory(raw)
    if c == "score": return score(raw)
    if c == "jq": return task(raw)
    if c == "time": return time(raw)
    if c.startswith("look "): return item(raw)
    return {"text": raw.strip()}

def look(raw):
    lines = [l.rstrip() for l in str(raw or "").splitlines()]
    out = {}
    # 房间名：标题行，允许 ★/☆
    for l in lines:
        m = re.match(r"^([^\s\-]{2,14})\s*-\s*(?:[★☆✦✧·\s].*)?$", l.strip())
        if m:
            out["room"] = m.group(1); break
    m = re.search(r"(?:方向|出口)有\s*([^\n。]+)", raw or "")
    if m:
        out["exits"] = re.findall(DIRS, m.group(1))
    items = []
    for l in lines:
        mm = re.match(r"^\s*(?:[一二三四五六七八九十百]+|\d+)\s*(?:个|枚|件|把|张|块|只|本|条)?\s*[\u4e00-\u9fa5]{1,6}\(([A-Za-z][A-Za-z ]{1,16})\)", l)
        if mm:
            e = mm.group(1).strip()
            if e and e not in items: items.append(e)
    if items: out["items"] = items
    npcs = []
    for l in lines:
        s = l.strip()
        if not s or s.startswith(("你可以", "这里", "耳边", "山谷")): continue
        if re.match(r"^\s*[一二三四五六七八九十\d]+", s): continue
        for cn, en in re.findall(r"([\u4e00-\u9fa5]{2,8})\(([A-Za-z][A-Za-z ]{1,14})\)", s):
            en = en.strip()
            if en and en not in npcs: npcs.append(en)
    if npcs: out["npcs"] = npcs
    # 描述：标题后到出口/NPC 前
    desc = []
    seen = False
    for l in lines:
        if l.strip().startswith(out.get("room", "\0")):
            seen = True; continue
        if seen and ("这里明显的出口" in l or "你可以看看" in l):
            break
        if seen and l.strip():
            desc.append(l.strip())
    if desc: out["desc"] = "\n".join(desc)[:1200]
    # 天气/季节：「阳春」: ...
    m = re.search(r"「([^」]+)」\s*[:：]\s*([^\n]+)", raw or "")
    if m: out["weather"] = {"season": m.group(1), "desc": m.group(2).strip()}
    return out

def hp(raw):
    def num(pat):
        m = re.search(pat, raw or "")
        return int(m.group(1)) if m else None
    out = {
        "food": num(r"【食物】\s*(-?\d+)"),
        "max_food": num(r"【食物】\s*-?\d+\s*/\s*(\d+)"),
        "water": num(r"【饮水】\s*(-?\d+)"),
        "max_water": num(r"【饮水】\s*-?\d+\s*/\s*(\d+)"),
        "qi": num(r"【气血】\s*(-?\d+)"),
        "max_qi": num(r"【气血】\s*-?\d+\s*/\s*(\d+)"),
        "jing": num(r"【精神】\s*(-?\d+)"),
        "max_jing": num(r"【精神】\s*-?\d+\s*/\s*(\d+)"),
        "jingli": num(r"【精力】\s*(-?\d+)"),
        "max_jingli": num(r"【精力】\s*-?\d+\s*/\s*(\d+)"),
        "neili": num(r"【内力】\s*(-?\d+)"),
        "max_neili": num(r"【内力】\s*-?\d+\s*/\s*(\d+)"),
        "potential": num(r"【潜能】\s*(\d+)"),
        "exp": num(r"【经验】\s*(\d+)"),
    }
    out = {k: v for k, v in out.items() if v is not None}
    m = re.search(r"【状态】\s*([^│\n]{0,40})", raw or "")
    if m: out["status_text"] = m.group(1).strip()
    return out

def inventory(raw):
    text = str(raw or "")
    # 只取背包框里的食物/容器区；谣言、聊天、地上物不能算背包
    block = ""
    m = re.search(r"\[食\s*物\](.*?)(?:\n\s*└|\n\s*>|$)", text, re.S)
    if m:
        block = m.group(1)
    else:
        block = text.split("> ")[0]
    items = []
    for cn, en in re.findall(r"([\u4e00-\u9fa5]{1,6})\(([A-Za-z][A-Za-z ]{1,16})\)", block):
        en = en.strip()
        if en and en not in items: items.append(en)
    out = {"inventory": items}
    m = re.search(r"你共携带([^\n，]+)", text)
    if m: out["carry"] = m.group(1).strip()
    # 装备槽单独记录，仍只来自装备框
    eq = []
    m = re.search(r"\[装\s*备\](.*?)(?:\[食\s*物\]|$)", text, re.S)
    if m:
        for cn, en in re.findall(r"([\u4e00-\u9fa5]{2,8})\(([A-Za-z][A-Za-z ]{1,16})\)", m.group(1)):
            if en.strip() and en.strip() not in eq: eq.append(en.strip())
    if eq: out["equipment"] = eq
    return out

def score(raw):
    out = {}
    # 存款：1黄金 / 存款：xx
    m = re.search(r"存款[:：]\s*([^\s│]+)", raw or "")
    if m: out["deposit"] = m.group(1)
    m = re.search(r"门派[:：]\s*([^\s│]+)", raw or "")
    if m: out["sect"] = m.group(1)
    m = re.search(r"年龄[:：]\s*([^\s│]+)", raw or "")
    if m: out["age"] = m.group(1)
    m = re.search(r"性别[:：]\s*([^\s│]+)", raw or "")
    if m: out["gender"] = m.group(1)
    m = re.search(r"杀生[:：]\s*(\d+)", raw or "")
    if m: out["kills"] = int(m.group(1))
    m = re.search(r"死亡[:：]\s*(\d+)", raw or "")
    if m: out["deaths"] = int(m.group(1))
    return out

def task(raw):
    for l in str(raw or "").splitlines():
        t = l.strip()
        if t and not t.startswith(">") and "北大侠客行" not in t:
            return {"task": t}
    return {}

def time(raw):
    out = {}
    m = re.search(r"北京时间\s*(\d{4})年(\d{1,2})月(\d{1,2})日\s*(\d{1,2})时(\d{1,2})分", raw or "")
    if m:
        out["beijing"] = f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d} {int(m.group(4)):02d}:{int(m.group(5)):02d}"
    m = re.search(r"剩余时间[:：]\s*([^\n]+)", raw or "")
    if m: out["buff_left"] = m.group(1).strip()
    return out

def item(raw):
    out = {}
    m = re.search(r"◇([^◇]+)◇", raw or "")
    if m: out["type"] = m.group(1)
    if "容器" in str(raw): out["container"] = True
    if "食物" in str(raw): out["food"] = True
    m = re.search(r"可以用来([^\n，。]+)", raw or "")
    if m: out["use"] = m.group(1).strip()
    m = re.search(r"里面装(满|了)([^\n。]*)", raw or "")
    if m:
        out["liquid"] = (m.group(1) + m.group(2)).strip()
    elif out.get("container"):
        # 没有液体行只说明“不知道”，不推断空
        out["liquid_unknown"] = True
    return out


def hpbrief(raw):
    """#exp,potential,max_neili,neili,max_jingli,jingli
       #max_qi,eff_qi,qi,max_jing,eff_jing,jing
    """
    ts = re.findall(r"#([0-9.,KkMm]+)", str(raw or ""))
    if len(ts) < 2:
        return {}
    a = [x for x in ts[0].split(",") if x]
    b = [x for x in ts[1].split(",") if x]
    def n(x):
        try:
            if x.endswith(("K","k")): return int(float(x[:-1]) * 1000)
            if x.endswith(("M","m")): return int(float(x[:-1]) * 1000000)
            return int(float(x))
        except Exception:
            return None
    out = {}
    keys_a = ("exp", "potential", "max_neili", "neili", "max_jingli", "jingli")
    keys_b = ("max_qi", "eff_qi", "qi", "max_jing", "eff_jing", "jing")
    for keys, vals in ((keys_a, a), (keys_b, b)):
        for k, v in zip(keys, vals):
            q = n(v)
            if q is not None: out[k] = q
    return out
