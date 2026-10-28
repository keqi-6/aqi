"""她脑中的世界：自己走出来的房间与路。
只记她真正见过、走过的东西——不是别人给的地图。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json, time, re

PATH = MUD + "/map.json"

def load():
    try: return json.load(open(PATH, encoding="utf-8"))
    except Exception: return {"rooms": {}, "edges": {}, "blocked": {}}

def save(d):
    json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def see_room(m, name, desc="", exits=None, items=None, npcs=None):
    try:
        from aqi.mind import belief as _b
        _b.observe("room", name); _b.note_landmark(name)
        for n in (npcs or []): _b.observe("npc", n)
    except Exception:
        pass
    if not name or name == "未知": return m
    r = m["rooms"].setdefault(name, {"first": time.strftime("%m-%d %H:%M"), "visits": 0,
                                     "desc": "", "items": [], "npcs": [], "exits": []})
    r["visits"] += 1
    r["last"] = time.strftime("%m-%d %H:%M")
    if desc and len(desc) > len(r.get("desc", "")): r["desc"] = desc[:120]
    if exits: r["exits"] = list(dict.fromkeys(r.get("exits", []) + list(exits)))
    if items: r["items"] = list(dict.fromkeys(items))[:8]
    if npcs: r["npcs"] = list(dict.fromkeys(npcs))[:6]
    return m

def record_move(m, frm, direction, to, ok=True):
    """记一条路：从 frm 往 direction 到 to；走不通也记，免得再撞。"""
    if not frm or frm == "未知": return m
    if ok and to and to != "未知":
        k = f"{frm}|{direction}"
        m["edges"][k] = to
        m.setdefault("edge_meta", {})[k] = {"source": "observed", "conf": 1.0, "ts": time.time()}
        m["blocked"].pop(k, None)
    else:
        m["blocked"][f"{frm}|{direction}"] = time.strftime("%m-%d %H:%M")
    return m

def known(m, room):
    """她在这一间房里已经知道什么。"""
    r = m["rooms"].get(room, {})
    exits = r.get("exits", [])
    learned = {d: m["edges"][f"{room}|{d}"] for d in exits if f"{room}|{d}" in m["edges"]}
    blocked = [d for d in exits if f"{room}|{d}" in m["blocked"]]
    untried = [d for d in exits if d not in learned and d not in blocked]
    return {"出口": exits, "走过的": learned, "走不通的": blocked, "没试过的": untried}

def get_shop(name):
    try:
        return list(((load().get("rooms") or {}).get(name) or {}).get("shop") or [])
    except Exception:
        return []

def record_shop(name, shop):
    """把某家店的货架/价格记在房间上，下次不用重新 list。"""
    try:
        m = load(); r = m["rooms"].setdefault(name, {"first": "", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": []})
        r["shop"] = [{"name": x.get("name"), "id": x.get("id"), "price": x.get("price")} for x in (shop or [])][:20]
        save(m)
    except Exception:
        pass

def summary(m, room):
    k = known(m, room)
    parts = []
    if k["走过的"]:
        parts.append("我记得：" + "；".join(f"往{d}是{v}" for d, v in k["走过的"].items()))
    if k["走不通的"]:
        parts.append("试过走不通：" + "、".join(k["走不通的"]))
    if k["没试过的"]:
        parts.append("还没试过：" + "、".join(k["没试过的"]))
    if not parts:
        parts.append("这地方我还没怎么走过")
    return "\n".join(parts)


# ---------- localmaps：游戏画的 ASCII 地图 → 世界模型 ----------
_ROOM_END = ("阁","堂","房","园","廊","门","号","铺","道","林","行","坡","桥","谷","镇","街","庄",
             "寺","楼","馆","店","室","场","院","山","河","湖","溪","井","泉","村","城","关","口","店","栈")
_SKIP = {"图例","扬州","柳秀山庄","北大侠客行","你可以看看","这里","出口","明显"}

def _labels(line):
    out = []
    for m in re.finditer(r"[\u4e00-\u9fa5]{2,12}(?:\d{1,2})?", line):
        raw = m.group(0)
        name = re.sub(r"\d+$", "", raw)
        if len(name) < 2 or name in _SKIP: continue
        if not (name.endswith(_ROOM_END) or 2 <= len(name) <= 10): continue
        # 排除纯描述词
        if any(k in name for k in ("可以","这里","出口","图例","山庄的")): continue
        out.append({"name": name, "x": (m.start() + m.end()) // 2, "start": m.start(), "end": m.end(), "y": 0})
    return out

def _between(line, a, b):
    return line[a:b]

def parse_localmap(raw):
    """把 localmaps 文本解析成 {rooms, edges}。只做几何，不猜剧情。"""
    lines = [l.rstrip("\n") for l in str(raw or "").splitlines()]
    # 去掉聊天/提示/图例之后的内容
    clean = []
    for l in lines:
        if l.strip().startswith((">>>", ">")) or "【" in l and "】" in l: continue
        clean.append(l)
        if "图例" in l: break
    labels = []
    for y, l in enumerate(clean):
        for x in _labels(l): x["y"] = y; labels.append(x)
    # 名字去重（同一名字取最靠上的）
    byname = {}
    for x in labels: byname.setdefault(x["name"], x)
    rooms = {n: {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": [],
                 "source": "localmaps", "conf": 0.5} for n in byname}
    edges = {}
    def put(a, d, b):
        if a == b: return
        k = f"{a}|{d}"
        if k not in edges: edges[k] = b
    # 横向：同一行，中间只有连接符/空白
    for y in range(len(clean)):
        row = [x for x in labels if x["y"] == y]
        row.sort(key=lambda z: z["x"])
        for a, b in zip(row, row[1:]):
            seg = _between(clean[y], a["end"], b["start"])
            if not seg: continue
            if re.search(r"[─\-—]{1,}", seg) and not re.search(r"[\u4e00-\u9fa5]", seg):
                put(a["name"], "east", b["name"]); put(b["name"], "west", a["name"])
    # 纵向/斜向：看连接符所在列，选择最近的目标标签；并列取左边
    def _cols_between(a, b):
        lo, hi = min(a["x"], b["x"]) - 2, max(a["x"], b["x"]) + 2
        out = []
        for y in range(a["y"] + 1, b["y"]):
            line = clean[y]
            for i, ch in enumerate(line):
                if ch in "│┃╱╲/\\∧∨" and lo <= i <= hi:
                    out.append(i)
        return out
    for a in labels:
        below = [b for b in labels if a["y"] < b["y"] <= a["y"] + 4]
        if not below: continue
        # 只考虑最近一行有连接符的候选
        cands = []
        for b in below:
            cols = _cols_between(a, b)
            if not cols: continue
            cx = min(cols, key=lambda x: abs(x - a["x"]))
            # 连接符离标签越近越好；落在标签内优先
            inside = b["start"] - 1 <= cx <= b["end"] + 1
            dist = 0 if inside else min(abs(cx - b["start"]), abs(cx - b["end"]))
            cands.append((b["y"], dist, b["start"], b, cx))
        if not cands: continue
        ymin = min(c[0] for c in cands)
        same = [c for c in cands if c[0] == ymin]
        # 先看谁真正接着连接符，再取靠左（ASCII 地图自左向右）
        same.sort(key=lambda c: (c[1], c[2]))
        b = same[0][3]
        put(a["name"], "south", b["name"]); put(b["name"], "north", a["name"])
    return {"rooms": rooms, "edges": edges}

def _merge_localmap(parsed, source="localmaps"):
    m = load()
    for name, info in (parsed.get("rooms") or {}).items():
        r = m["rooms"].setdefault(name, info)
        if r.get("source") != "localmaps": continue
        for k, v in (info or {}).items():
            r.setdefault(k, v)
    for k, v in (parsed.get("edges") or {}).items():
        frm, d = k.split("|", 1)
        old = m["edges"].get(k)
        if old in (None, "", v):
            m["edges"][k] = v
            m.setdefault("edge_meta", {}).setdefault(k, {"source": source, "conf": 0.55, "ts": time.time()})
        else:
            meta = (m.get("edge_meta") or {}).get(k) or {}
            # 亲自走过的边优先；低置信的旧几何边可被新图修正
            if meta.get("source") == "observed":
                continue
            m["edges"][k] = v
            m.setdefault("edge_meta", {})[k] = {"source": source, "conf": 0.55, "ts": time.time()}
    save(m)
    return {"rooms": len(parsed.get("rooms") or {}), "edges": len(parsed.get("edges") or {}), "source": source}

def learn_localmap(raw, semantic=True):
    """合并 localmaps：优先让理解层读图，失败再用几何兜底；只补未知/不冲突的边。"""
    if semantic:
        try:
            from aqi.mind import understand
            u = understand.parse("localmap", raw, {}, {})
            if u and (u.get("rooms") or u.get("edges")):
                rooms = {re.sub(r"\d+$", "", str(n)).strip(): {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [],
                             "exits": [], "source": "localmaps", "conf": 0.55} for n in u.get("rooms") or [] if str(n).strip()}
                edges = {}
                OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
                for e in (u.get("edges") or []):
                    a = re.sub(r"\d+$", "", str(e["from"])).strip()
                    b = re.sub(r"\d+$", "", str(e["to"])).strip()
                    d = e["dir"]
                    rooms.setdefault(a, {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": [], "source": "localmaps", "conf": 0.55})
                    rooms.setdefault(b, {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": [], "source": "localmaps", "conf": 0.55})
                    edges.setdefault(f"{a}|{d}", b)
                    edges.setdefault(f"{b}|{OPP[d]}", a)
                return _merge_localmap({"rooms": rooms, "edges": edges}, source="llm")
        except Exception:
            pass
    parsed = parse_localmap(raw)
    return _merge_localmap(parsed, source="geometry")


if __name__ == "__main__":
    import sys, json
    if len(sys.argv) >= 2 and sys.argv[1] == "localmap":
        raw = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else sys.stdin.read()
        print(json.dumps(learn_localmap(raw), ensure_ascii=False))
    elif len(sys.argv) >= 2 and sys.argv[1] == "parse-localmap":
        raw = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else sys.stdin.read()
        print(json.dumps(parse_localmap(raw), ensure_ascii=False, indent=1))
    else:
        print("用法: worldmap.py localmap <file|-> | parse-localmap <file|->")
