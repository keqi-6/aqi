"""值得注意的信息：从原始屏幕抽取"对当下有用"的知识（价格/货物/NPC 的话/提示）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json, os, re

PATH = MUD + "/notes.jsonl"

SHOP = re.compile(r"([\u4e00-\u9fa5]{1,10})\(([A-Za-z][A-Za-z ]{1,16})\)\s*[│|]\s*([^\n│|]{2,16})")
TALK = re.compile(r"([\u4e00-\u9fa5]{2,8})[^\n]{0,6}(?:说道|答道|问道|笑道|喊道)[:：]\s*([^\n]{2,80})")
HINT = re.compile(r"[（(]([a-z][a-z ]{2,20})[)）]")
FOODW = ("吃", "食", "饭", "鸡腿", "野果", "干粮", "肉", "包子", "面")
WATERW = ("喝", "水", "酒", "茶", "泉", "溪", "河", "井")
MONEYW = ("文", "两", "银", "铜板", "钱", "买", "卖")

def extract(raw, room="", npcs=None):
    facts = []
    raw = raw or ""
    for m in SHOP.finditer(raw):
        price = m.group(3).strip()
        if not any(w in price for w in MONEYW):
            continue
        facts.append({"kind": "货物", "text": f"{room}有{m.group(1)}({m.group(2)})，{price}", "value": 0.85})
    for m in TALK.finditer(raw):
        facts.append({"kind": "对话", "text": f"{m.group(1)}说：{m.group(2)[:60]}", "value": 0.7})
    for m in HINT.finditer(raw):
        facts.append({"kind": "提示", "text": f"{room}：可以用 {m.group(1)}", "value": 0.6})
    for l in raw.splitlines():
        s = l.strip()
        if len(s) < 8: continue
        if any(w in s for w in FOODW) and any(w in s for w in MONEYW):
            facts.append({"kind": "食物信息", "text": f"{room}：{s[:60]}", "value": 0.9})
        elif any(w in s for w in WATERW) and any(w in s for w in MONEYW):
            facts.append({"kind": "饮水信息", "text": f"{room}：{s[:60]}", "value": 0.85})
    seen, out = set(), []
    for f in facts:
        k = f["text"][:40]
        if k in seen: continue
        seen.add(k); out.append(f)
    return out

def save(facts, room=""):
    if not facts: return 0
    n = 0
    try:
        from aqi.core import store as S
        from aqi.memory import facade
        for x in facts:
            facade.put("notes", x["text"], kind=x["kind"], importance=x.get("value", 0.5),
                  meta={"room": room}, world="mud")
    except Exception:
        pass
    return n

def recent(k=5, room=None):
    if not os.path.exists(PATH): return []
    out = []
    for line in open(PATH, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if room and r.get("room") != room: continue
        out.append(r)
    return out[-k:]

if __name__ == "__main__":
    sample = "│烧刀子(Shaodaozi)                           │九十文铜板                    │\n老汉看了你一眼，说道：对不起。"
    for f in extract(sample, "酒铺"): print(f)
