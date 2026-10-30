"""解析层：只从"一次捕获"里读，缺什么就返回 None。
不合并旧值、不猜——旧值的合并交给上层显式决定。
"""
import re

DIRS = "northeast|northwest|southeast|southwest|north|south|east|west|up|down|ne|nw|se|sw|n|s|e|w|u|d"
NOISE = {"river", "path", "look", "air", "lake", "hulu", "ye guo", "guo", "zhaopai"}

def _lines(raw):
    return [l.rstrip() for l in (raw or "").splitlines()]

def look(raw):
    """房间/出口/描述物品/实体区 NPC；聊天行和描述里的物品不算 NPC。"""
    lines = [l.rstrip() for l in str(raw or "").splitlines()]
    out = {}
    room_idx = None
    for i, l in enumerate(lines):
        m = re.match(r"^([^\s\-【]{2,14})\s*-\s*(?:[★☆✦✧·\s].*)?$", l.strip())
        if m:
            out["room"] = m.group(1); room_idx = i; break
    if room_idx is None:
        room_idx = 0
    body = lines[room_idx:]

    exit_idx = None
    for i, l in enumerate(body):
        # 出口行不靠形容词短语表（“明显的/唯一的/…”会随服务器文案变），
        # 靠结构：句子在“方向/出口”之后只剩方向词与连接词，没有别的实词。
        m = re.search(r"(?:方向|出口)[有是]?\s*([^\n。]+)", l)
        if not m:
            continue
        dirs = re.findall(DIRS, m.group(1))
        if not dirs:
            continue
        rest = re.sub(r"[、，,和|/　\s]", "", re.sub(DIRS, "", m.group(1)))
        if rest:            # 还有别的实词 → 这是描述句，不是出口行
            continue
        out["exits"] = dirs
        exit_idx = i
        break
    desc_lines = body[1:exit_idx] if exit_idx is not None else body[1:]
    entity_lines = body[exit_idx + 1:] if exit_idx is not None else []

    items = []
    item_re = re.compile(r"(?:[一二两三四五六七八九十百]+|\d+)\s*(?:张|个|枚|件|把|块|只|本|条|口|座|间)?\s*[^\s(（]{0,10}\(([A-Za-z][A-Za-z ]{1,16})\)")
    for l in body[1:]:
        for e in item_re.findall(l):
            e = e.strip()
            if e and e not in items:
                items.append(e)
    if items:
        out["items"] = items

    npcs = []
    for l in entity_lines:
        s = l.strip()
        if not s or s.startswith(">") or s.startswith("【"):
            continue
        if any(k in s for k in ("QQ群", "谣言", "闲聊", "【图片", "【表情", "【系统")):
            continue
        if re.match(r"^\s*(?:[一二两三四五六七八九十百]+|\d+)\s*(?:张|个|枚|件|把|块|只|本|条|口|座|间)", s):
            continue
        for cn, en in re.findall(r"([\u4e00-\u9fa5]{2,8})\(([A-Za-z][A-Za-z ]{1,14})\)", s):
            en = en.strip()
            if en and en not in npcs and en not in items:
                npcs.append(en)
    if npcs:
        out["npcs"] = npcs

    desc = []
    for l in desc_lines:
        t = l.strip()
        if not t or t.startswith("【"):
            continue
        desc.append(t)
    if desc:
        out["desc"] = "\n".join(desc)[:1200]

    m = re.search(r"「([^」]+)」\s*[:：]\s*([^\n]+)", raw or "")
    if m:
        out["weather"] = {"season": m.group(1), "desc": m.group(2).strip()}
    return out

def hp(raw):
    """hp 框里的数值与状态文字。"""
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

def cash_value(text):
    """现金字符串 → 铜板值；1 白银=100 铜板，1 黄金=10000 铜板。"""
    t = str(text or "")
    total = 0
    for kind, mult in (("黄金", 10000), ("白银", 100), ("铜板", 1)):
        m = re.search(rf"{kind}[×x]?\s*(\d+)", t)
        if m:
            total += int(m.group(1)) * mult
    return total


def wealth(raw):
    """从 i 的[财宝]框取现金，不把 score 的存款混进来。"""
    m = re.search(r"\[财\s*宝\](.*?)(?:\n\s*[├└]|\n\s*>|$)", str(raw or ""), re.S)
    block = m.group(1) if m else ""
    vals = re.findall(r"(?:黄金|白银|铜板)[×x]?\s*\d+", block)
    return " ".join(dict.fromkeys(vals))


def money_flags(raw):
    """从回显里识别"没钱"这类状态。"""
    flags = {}
    if "穷光蛋" in (raw or "") or "没有钱" in (raw or "") or "钱不够" in (raw or ""):
        flags["broke"] = True
    return flags

def shop(raw):
    """解析商店货架：| │烧刀子(Shaodaozi) │九十文铜板 │"""
    out = []
    for line in (raw or "").splitlines():
        m = re.search(r"([\u4e00-\u9fa5]{1,10})\(([A-Za-z][A-Za-z ]{1,16})\)\s*[│|]\s*([^│|]{2,20})", line)
        if m:
            out.append({"name": m.group(1), "id": m.group(2).strip(), "price": m.group(3).strip()})
    return out

def inventory_counts(raw):
    """i 框里的物品数量；只在数量明确时返回。"""
    t = str(raw or "")
    m = re.search(r"\[食\s*物\](.*?)(?:\n\s*└|\n\s*>|$)", t, re.S)
    block = m.group(1) if m else t.split("> ")[0]
    out = {}
    for _cn, en, n in re.findall(r"([\u4e00-\u9fa5]{1,8})\(([A-Za-z][A-Za-z ]{1,16})\)\s*[×x*]\s*(\d+)", block):
        out[en.strip()] = int(n)
    return out


def inventory_detail(raw):
    """背包唯一实现：只取 [食物] 框；谣言/聊天/装备/地上物不算背包。

    返回 inventory/wealth/carry/equipment；共享原语只此一份，
    aqi2 的命令分发只能转调这里，不能另写一套。
    """
    text = str(raw or "")
    block = ""
    m = re.search(r"\[食\s*物\](.*?)(?:\n\s*└|\n\s*>|$)", text, re.S)
    block = m.group(1) if m else text.split("> ")[0]
    items = []
    for cn, en in re.findall(r"([\u4e00-\u9fa5]{1,6})\(([A-Za-z][A-Za-z ]{1,16})\)", block):
        en = en.strip()
        if en and en not in items:
            items.append(en)
    out = {"inventory": items}
    # 数量是背包的一部分（raw 的 ×N）；单写者仍是 inventory_counts，这里只做挂载
    try:
        counts = inventory_counts(text)
    except Exception:
        counts = {}
    if counts:
        out["counts"] = counts
    w = wealth(text)
    if w:
        out["wealth"] = w
    m = re.search(r"你共携带([^\n，]+)", text)
    if m:
        out["carry"] = m.group(1).strip()
    eq = []
    m = re.search(r"\[装\s*备\](.*?)(?:\[食\s*物\]|$)", text, re.S)
    if m:
        for cn, en in re.findall(r"([\u4e00-\u9fa5]{2,8})\(([A-Za-z][A-Za-z ]{1,16})\)", m.group(1)):
            en = en.strip()
            if en and en not in eq:
                eq.append(en)
    if eq:
        out["equipment"] = eq
    return out


def inventory(raw):
    """背包物品英文名；与 inventory_detail 共用同一实现。"""
    return inventory_detail(raw).get("inventory", [])

if __name__ == "__main__":
    from aqi.body import capture
    for cmd in ("look", "hp", "i"):
        raw = capture.for_cmd(cmd)
        fn = {"look": look, "hp": hp, "i": inventory}[cmd]
        print(cmd, "->", fn(raw))
