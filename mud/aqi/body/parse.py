"""解析层：只从"一次捕获"里读，缺什么就返回 None。
不合并旧值、不猜——旧值的合并交给上层显式决定。
"""
import re

DIRS = "northeast|northwest|southeast|southwest|north|south|east|west|up|down|ne|nw|se|sw|n|s|e|w|u|d"
NOISE = {"river", "path", "look", "air", "lake", "hulu", "ye guo", "guo", "zhaopai"}

def _lines(raw):
    return [l.rstrip() for l in (raw or "").splitlines()]

def look(raw):
    """房间、出口、地上物、在场的人。缺的字段不出现。"""
    out = {}
    ls = _lines(raw)
    for l in ls:
        # 房间标题可能带 ★/☆ 标记，例如「柳秀山庄正厅 - ★」
        m = re.match(r"^([^\s\-]{2,14})\s*-\s*(?:[★☆✦✧·\s].*)?$", l.strip())
        if m:
            out["room"] = m.group(1)
    m = re.search(r"(?:方向|出口)有\s*([^\n。]+)", raw or "")
    if m:
        out["exits"] = re.findall(DIRS, m.group(1))
    items = []
    for l in ls:
        mm = re.match(r"^\s*(?:[一二三四五六七八九十百]+|\d+)\s*(?:个|枚|件|把|张|块|只|本|条)?\s*[\u4e00-\u9fa5]{1,6}\(([A-Za-z][A-Za-z ]{1,16})\)", l)
        if mm:
            e = mm.group(1).strip()
            if e and e not in items: items.append(e)
    if items: out["items"] = items
    npcs = []
    for l in ls:
        s = l.strip()
        if not s or s.startswith(("你可以", "这里", "耳边", "山谷")): continue
        if re.match(r"^\s*[一二三四五六七八九十\d]+", s): continue
        for cn, en in re.findall(r"([\u4e00-\u9fa5]{2,8})\(([A-Za-z][A-Za-z ]{1,14})\)", s):
            en = en.strip()
            if en.lower() in NOISE or en in npcs: continue
            npcs.append(en)
    if npcs: out["npcs"] = npcs
    if not out.get("room") and not out.get("exits"):
        return {}   # 这一段不是房间描述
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
        "jingli": num(r"【精力】\s*(-?\d+)"),
        "max_jingli": num(r"【精力】\s*-?\d+\s*/\s*(\d+)"),
    }
    out = {k: v for k, v in out.items() if v is not None}
    m = re.search(r"【状态】\s*([^│\n]{0,40})", raw or "")
    if m: out["status_text"] = m.group(1).strip()
    return out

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

INV_NOISE = {"look", "river", "path", "air", "lake", "zhaopai", "gate", "say", "hp", "i"}

def inventory(raw):
    """背包框里的物品英文名（过滤"你可以看看(look)"这类提示）。"""
    items = []
    for cn, en in re.findall(r"([\u4e00-\u9fa5]{1,6})\(([A-Za-z][A-Za-z ]{1,16})\)", raw or ""):
        en = en.strip()
        if not en or en.lower() in INV_NOISE: continue
        if en not in items: items.append(en)
    return items

if __name__ == "__main__":
    from aqi.body import capture
    for cmd in ("look", "hp", "i"):
        raw = capture.for_cmd(cmd)
        fn = {"look": look, "hp": hp, "i": inventory}[cmd]
        print(cmd, "->", fn(raw))
