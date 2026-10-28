"""CLI raw → 结构化 Observation。只解析回显，不推断旧状态。"""
import re
from aqi.body import parse as _gparse

DIRS = "northeast|northwest|southeast|southwest|north|south|east|west|up|down|ne|nw|se|sw|n|s|e|w|u|d"

def dispatch(cmd, raw):
    c = str(cmd or "").strip().lower()
    if c == "look": return look(raw)
    if c == "hp": return hp(raw)
    if c == "hpbrief": return hpbrief(raw)
    if c == "i" or c == "inventory": return inventory(raw)
    if c == "score" or c == "sc": return score(raw)
    if c == "jq" or c == "quest": return task(raw)
    if c == "time": return time(raw)
    if c == "skills": return skills(raw)
    if c == "localmaps": return localmaps(raw)
    if c == "help" or c.startswith("help "): return help_page(c, raw)
    if c == "date": return {"text": raw.strip()}
    if c == "list": return shop_list(raw)
    if c.startswith("ask "): return ask(str(cmd or ""), raw)
    if c.startswith("look "): return item(raw, str(cmd or "").strip()[5:].strip())
    if c in DIRS.split("|") or c.startswith("climb "):
        return {"direction": c, "text": raw.strip()}
    if c in ("say", "tell", "reply", "whisper"):
        return {"text": raw.strip()}
    return {"text": raw.strip()}

def look(raw):
    return _gparse.look(raw)

def hp(raw):
    return _gparse.hp(raw)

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
    try:
        from aqi.body import parse as _bp
        _w = _bp.wealth(text)
        if _w:
            out["wealth"] = _w
    except Exception:
        pass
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
    """score 是密集的“标签：值”表格；保留原字段，也做通用键值抽取。"""
    t = str(raw or "")
    out = {}
    for k, v in re.findall(r"([\u4e00-\u9fa5]{2,6})[:：]\s*([^\s│]+)", t):
        out[k] = v
    # 常用别名，保持旧调用兼容
    for cn, en in (("存款", "deposit"), ("门派", "sect"), ("年龄", "age"),
                   ("性别", "gender"), ("国籍", "nationality"), ("户籍", "hometown"),
                   ("身高", "height"), ("体重", "weight"), ("道德", "morality"),
                   ("声望", "reputation"), ("职业", "job")):
        if cn in out:
            out[en] = out[cn]
    # 属性是“膂力：[ 20]”格式，不在上面的键值里
    for k in ("膂力", "悟性", "根骨", "身法", "福缘", "容貌", "灵性", "胆识"):
        m = re.search(rf"{k}：\s*\[\s*([^\]]+)\]", t)
        if m:
            out[k] = m.group(1).strip()
    m = re.search(r"([\u4e00-\u9fa5]{2,8})\(([A-Za-z][A-Za-z ]{1,16})\)", t)
    if m:
        out.setdefault("name", m.group(1))
        out.setdefault("id", m.group(2).strip())
    for cn, en in (("杀生", "kills"), ("死亡", "deaths"), ("被杀", "killed")):
        m = re.search(rf"{cn}[:：]\s*(\d+)", t)
        if m:
            out[en] = int(m.group(1))
    return out

def task(raw):
    # jq 回显前面可能夹着谣言/闲聊/群消息；任务本身是第一条“非噪声”文本。
    noise = ("【谣言】", "【闲聊】", "【北侠QQ群】", "【图片", "【表情",
             "【动画表情", "【系统】", "【公告】")
    keep = []
    for l in str(raw or "").splitlines():
        t = l.strip()
        if not t or t.startswith(">") or "北大侠客行" in t:
            continue
        if any(k in t for k in noise):
            continue
        keep.append(t)
    if keep:
        hints = ("任务", "复命", "完成", "到", "去", "找", "问", "杀", "送",
                 "取", "买", "卖", "交给", "打听", "前往", "带回", "救",
                 "护送", "调查", "拜", "学", "练", "闯荡", "票号", "客栈")
        status = ("渴", "饿", "疲倦", "眼冒金星", "全身无力", "受伤", "中毒",
                  "健康", "气血", "精神", "精力", "昏迷")
        bad = ("干的不错", "奖励", "经验", "潜能", "jobquery", "你可以用",
               "你现在应该", "【", "公告")
        def _score(x):
            sc = 0
            if re.search(r"\([a-z][a-z ]{1,24}\)", x):
                sc += 5
            sc += sum(2 for w in hints if w in x)
            if any(w in x for w in bad):
                sc -= 100
            if any(w in x for w in status):
                sc -= 20
            return sc
        pick = max(keep, key=_score)
        if _score(pick) < 0:
            pick = next((x for x in keep if not any(w in x for w in bad)), keep[0])
        return {"task": pick, "lines": keep[:4]}
    return {}

def skills(raw):
    t = str(raw or "").strip()
    if "没有学会" in t or "没学会" in t:
        return {"none": True, "skills": [], "text": t}
    names = re.findall(r"([\u4e00-\u9fa5]{2,10})\s*[（(]", t)
    return {"none": False, "skills": names, "text": t}


def localmaps(raw):
    """保留 ASCII 原文；能解析就附带 rooms/edges，失败也不丢 raw。"""
    out = {"ascii": str(raw or "")}
    try:
        from aqi.world.map import parse_localmap
        p = parse_localmap(raw)
        out["rooms"] = p.get("rooms") or {}
        out["edges"] = p.get("edges") or {}
    except Exception:
        pass
    return out


def help_page(cmd, raw):
    t = str(raw or "").strip()
    c = str(cmd or "").strip().lower()
    topic = c[5:].strip() if c.startswith("help ") else ""
    if c == "help" or topic in ("", "cmds"):
        try:
            from aqi2.help import topics
            tops = topics(raw)
        except Exception:
            tops = []
        if not tops and c == "help":
            # 顶层 help 是「help list  《...》」这种条目，不是 "topic：" 列表
            tops = sorted(set(re.findall(r"help\s+([a-z][a-z0-9_-]+)\s+《", t)))
        return {"topic": ("top" if c == "help" else "cmds"),
                "topics": tops, "text": t, "empty": not t}
    return {"topic": topic, "text": t, "empty": len(t) < 5}


def shop_list(raw):
    try:
        from aqi.body.parse import shop
        items = shop(raw)
    except Exception:
        items = []
    return {"shop": items, "text": str(raw or "").strip()}


def ask(cmd, raw):
    m = re.match(r"ask\s+(.+?)\s+about\s+(.+)$", str(cmd or ""), re.I)
    return {"npc": (m.group(1).strip() if m else ""),
            "topic": (m.group(2).strip() if m else ""),
            "text": str(raw or "").strip()}


def time(raw):
    out = {}
    m = re.search(r"北京时间\s*(\d{4})年(\d{1,2})月(\d{1,2})日\s*(\d{1,2})时(\d{1,2})分", raw or "")
    if m:
        out["beijing"] = f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d} {int(m.group(4)):02d}:{int(m.group(5)):02d}"
    m = re.search(r"剩余时间[:：]\s*([^\n]+)", raw or "")
    if m: out["buff_left"] = m.group(1).strip()
    return out

def item(raw, target=""):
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
    if out:
        return out
    # look NPC/方向等没有物品类型：保留 raw + target，不编字段
    return {"target": target or "", "text": str(raw or "").strip()}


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
