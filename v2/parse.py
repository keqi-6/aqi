"""MUD 回显解析：只做协议事实，不判断语义/成败。"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]|\x1b\][^\x07]*\x07")
DIRS = ("north", "south", "east", "west", "northeast", "northwest",
        "southeast", "southwest", "up", "down", "n", "s", "e", "w",
        "ne", "nw", "se", "sw", "u", "d")
DIR_RE = re.compile(r"\b(" + "|".join(sorted(DIRS, key=len, reverse=True)) + r")\b")
ITEM_ID = re.compile(r"([A-Za-z][A-Za-z ]{1,16})")
ROOM = re.compile(r"^\s*([^\s].{0,18}?)\s+-\s*(?:[★☆✦✧·]\s*)?$")


@dataclass
class Frame:
    kind: str
    fields: dict = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)
    raw: str = ""


def clean(raw: str) -> str:
    return ANSI.sub("", raw or "").replace("\r", "")


def look(raw: str) -> Frame:
    text = clean(raw)
    lines = text.splitlines()
    out = {}
    missing = []
    room_idx = None
    for i, line in enumerate(lines[:8]):
        m = ROOM.match(line)
        if m:
            out["room"] = m.group(1).strip()
            room_idx = i
            break
    if room_idx is None:
        missing.append("room")
        return Frame("look", out, missing, raw)

    exit_idx = None
    exits = []
    for i in range(room_idx + 1, len(lines)):
        line = lines[i]
        if ("出口" in line or "方向有" in line) and DIR_RE.search(line):
            found = DIR_RE.findall(line)
            if found:
                exits = list(dict.fromkeys(found))
                exit_idx = i
                break
    if exit_idx is None:
        missing.append("exits")
        exit_idx = room_idx
    else:
        out["exits"] = exits

    desc = []
    for line in lines[room_idx + 1:exit_idx]:
        t = line.strip()
        if not t or t.startswith("【"):
            continue
        if t.startswith("「") and "」" in t:
            season, _, weather = t.partition("」")
            out["weather"] = {"season": season.strip("「"), "desc": weather.lstrip("：: ").strip()}
            continue
        desc.append(t)
    if desc:
        out["desc"] = "\n".join(desc)[:1200]

    # 出口之后：按“数量词 / 标题前缀 / 空行分组”区分物品与 NPC。
    items, npcs = [], []
    groups, cur = [], []
    for line in lines[exit_idx + 1:]:
        if line.strip():
            cur.append(line)
        elif cur:
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)

    def is_item(line: str) -> bool:
        s = line.strip()
        if re.match(r"^(?:[一二两三四五六七八九十百]+|\d+)\s*(?:张|个|枚|件|把|块|只|本|条|口|座|间)", s):
            return True
        prefix = s[:s.rfind("(")] if "(" in s else s
        if "「" in prefix or "」" in prefix or " " in prefix:
            return False
        return True

    for gi, group in enumerate(groups):
        for line in group:
            s = line.strip()
            if not s or s.startswith((">", "【")) or "(" not in s:
                continue
            if len(groups) > 1:
                target = items if gi == 0 else npcs
            else:
                target = items if is_item(s) else npcs
            for e in ITEM_ID.findall(s[s.rfind("("):]):
                e = e.strip()
                if e and e not in items and e not in npcs:
                    target.append(e)
    if items:
        out["items"] = items
    if npcs:
        out["npcs"] = npcs
    return Frame("look", out, missing, raw)

    exit_idx = None
    exits = []
    for i in range(room_idx + 1, len(lines)):
        line = lines[i]
        if ("出口" in line or "方向有" in line) and DIR_RE.search(line):
            found = DIR_RE.findall(line)
            if found:
                exits = list(dict.fromkeys(found))
                exit_idx = i
                break
    if exit_idx is None:
        missing.append("exits")
        exit_idx = room_idx
    else:
        out["exits"] = exits

    desc = []
    for line in lines[room_idx + 1:exit_idx]:
        t = line.strip()
        if not t or t.startswith("【"):
            continue
        if t.startswith("「") and "」" in t:
            season, _, weather = t.partition("」")
            out["weather"] = {"season": season.strip("「"), "desc": weather.lstrip("：: ").strip()}
            continue
        desc.append(t)
    if desc:
        out["desc"] = "\n".join(desc)[:1200]

    # 出口之后：第一组是地面物品，空行后第二组是 NPC。
    groups, cur = [], []
    for line in lines[exit_idx + 1:]:
        t = line.rstrip()
        if t.strip():
            cur.append(t)
        elif cur:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)

    items = []
    item_lines = set()
    if groups:
        for line in groups[0]:
            s = line.strip()
            if not s or s.startswith((">", "【")):
                continue
            # 去掉数量词：二枚野果(Ye guo) / 三个葫芦(Hulu) / 葫芦(Hulu)×28
            body = re.sub(r"^(?:[一二两三四五六七八九十百]+|\d+)\s*(?:张|个|枚|件|把|块|只|本|条|口|座|间)?\s*", "", s)
            for e in ITEM_ID.findall(body):
                e = e.strip()
                if e and e not in items:
                    items.append(e)
            item_lines.add(line)
    if items:
        out["items"] = items

    npcs = []
    npc_groups = groups[1:] if len(groups) > 1 else []
    for group in npc_groups:
        for line in group:
            s = line.strip()
            if not s or s.startswith((">", "【")) or line in item_lines:
                continue
            if "(" not in s:
                continue
            for e in ITEM_ID.findall(s[s.rfind("("):]):
                e = e.strip()
                if e and e not in npcs and e not in items:
                    npcs.append(e)
    # 无空行分组时，用“标题 + 名字(A shu)”结构兜底
    if not npc_groups and groups:
        for line in groups[0]:
            s = line.strip()
            if "(" in s and re.match(r"^[^\s(（]+\s+[^\s(（]+\(", s):
                for e in ITEM_ID.findall(s[s.rfind("("):]):
                    e = e.strip()
                    if e and e not in npcs and e not in items:
                        npcs.append(e)
    if npcs:
        out["npcs"] = npcs
    return Frame("look", out, missing, raw)


def hp(raw: str) -> Frame:
    text = clean(raw)
    out = {}
    missing = []
    for key, label in (("food", "食物"), ("water", "饮水"), ("qi", "气血"),
                       ("jing", "精神"), ("jingli", "精力"), ("neili", "内力")):
        m = re.search(rf"【{label}】\s*(-?\d+)\s*/\s*(\d+)", text)
        if m:
            out[key] = int(m.group(1))
            out["max_" + key] = int(m.group(2))
        else:
            missing.append(key)
    m = re.search(r"【状态】\s*([^│\n]{0,40})", text)
    if m:
        out["status_text"] = m.group(1).strip()
    else:
        missing.append("status_text")
    return Frame("hp", out, missing, raw)


def inventory(raw: str) -> Frame:
    text = clean(raw)
    out = {"inventory": [], "counts": {}}
    m = re.search(r"共携带([^\s，。]+)件器物", text)
    if m:
        out["carry"] = m.group(1) + "件器物"
    for line in text.splitlines():
        s = line.strip().strip("│┌├└─ ")
        if not s or s.startswith((">", "【")):
            continue
        if "--" in s or "[" in s:
            continue
        for name, n in re.findall(r"\(([A-Za-z][A-Za-z ]{1,16})\)(?:×(\d+))?", s):
            name = name.strip()
            if not name or name.lower() in {"the", "and"}:
                continue
            if name not in out["inventory"]:
                out["inventory"].append(name)
            if n:
                out["counts"][name] = int(n)
    # 去掉装备栏误抓的英文碎片：只保留至少出现过一次的中文名前后文
    return Frame("inventory", out, [], raw)
