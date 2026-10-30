"""她脑中的世界：自己走出来的房间与路。
只记她真正见过、走过的东西——不是别人给的地图。
"""
import os, sys, json, time, re
sys.path.insert(0, os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD

# 测试/隔离环境用 AQI_RUNTIME；生产默认 MUD。
PATH = os.path.join(os.environ.get("AQI_RUNTIME") or MUD, "map.json")

def _blank():
    return {"rooms": {}, "edges": {}, "blocked": {}, "edge_meta": {}}

def _normalize(d):
    if not isinstance(d, dict):
        return _blank()
    out = _blank()
    out.update(d)
    for k in ("rooms", "edges", "blocked", "edge_meta"):
        if not isinstance(out.get(k), dict):
            out[k] = {}
    return out

def load():
    try:
        return _normalize(json.load(open(PATH, encoding="utf-8")))
    except Exception:
        return _blank()

def save(d):
    d = _normalize(d)
    tmp = PATH + ".tmp"
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, PATH)

def see_room(m, name, desc="", exits=None, items=None, npcs=None):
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

def edge_usable(m, key, now=None):
    """边可用性：blocked/stale 才不可用；localmap/geometry 是 guidance，可走但需执行验证。"""
    if key in ((m or {}).get("blocked") or {}):
        return False
    meta = ((m or {}).get("edge_meta") or {}).get(key) or {}
    if meta.get("stale"):
        return False
    return True


def sync_exits(m, room, exits, now=None):
    """用当前房间的 look exits 校正边：有则激活，无则 block；不猜目标。

    空 exits 是“没看到”，不是“没有出口”，不得据此封路。
    """
    if not exits:
        return m
    import time as _t
    now = _t.time() if now is None else float(now)
    cur = set(str(x) for x in (exits or []))
    m.setdefault("blocked", {})
    m.setdefault("edge_meta", {})
    from aqi.body.canon import DIR_ALIAS
    for k in list((m.get("edges") or {})):
        if "|" not in k:
            continue
        frm, d = k.split("|", 1)
        if frm != room:
            continue
        if not d.strip():
            # R4：空方向边不可能出现在 look exits 里 → 直接判死，别一直留着
            m["edge_meta"][k] = dict(m["edge_meta"].get(k) or {}, stale=True)
            m["blocked"][k] = _t.strftime("%m-%d %H:%M", _t.localtime(now))
            continue
        # 只校正普通方向边；climb path 这类特殊命令不在 look exits 里，
        # 不能因为 exits 列表没有它就把已观测的特殊边封掉。
        if d not in DIR_ALIAS:
            continue
        meta = m["edge_meta"].setdefault(k, {"source": "unknown", "conf": 0.3})
        _cd = DIR_ALIAS.get(d, d)
        if d in cur or _cd in cur:
            meta["stale"] = False
            meta["last_seen"] = now
            m["blocked"].pop(k, None)
        else:
            meta["stale"] = True
            m["blocked"][k] = _t.strftime("%m-%d %H:%M", _t.localtime(now))
    r = m["rooms"].setdefault(room, {"first": "", "visits": 0, "desc": "", "items": [], "npcs": [], "exits": []})
    if exits:
        r["exits"] = list(cur)
    return m


def step_usable(m, room, step):
    """这一步是否可用：普通出口，或已观测且未 blocked 的特殊命令边。"""
    step = str(step or "").strip()
    if not step or not room:
        return False
    r = (m.get("rooms") or {}).get(room) or {}
    if step in (r.get("exits") or []):
        return True
    k = f"{room}|{step}"
    return k in (m.get("edges") or {}) and edge_usable(m, k)


def record_gate(m, frm, direction, to, ttl=15):
    """开门成功后写一条有时效的动态边；过期自动不可导航。"""
    k = f"{frm}|{direction}"
    m["edges"][k] = to
    m.setdefault("edge_meta", {})[k] = {"source": "observed", "conf": 1.0,
                                        "ts": time.time(), "dynamic": "gate",
                                        "expires": time.time() + float(ttl)}
    m.setdefault("blocked", {}).pop(k, None)
    return m


def record_move(m, frm, direction, to, ok=True):
    """记一条路：从 frm 往 direction 到 to；走不通也记，免得再撞。

    R4：没有方向/目标就不写——空方向键（`A|`）永远对不上 look exits，
    也不会被 sync_exits 校正，只会在图里烂着。
    """
    if not frm or frm == "未知": return m
    if not str(direction or "").strip(): return m
    if ok and (not to or to == "未知"): return m
    OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
           "northeast": "southwest", "southwest": "northeast",
           "northwest": "southeast", "southeast": "northwest",
           "up": "down", "down": "up",
           "n": "s", "s": "n", "e": "w", "w": "e",
           "ne": "sw", "sw": "ne", "nw": "se", "se": "nw", "u": "d", "d": "u"}
    if ok and to and to != "未知":
        k = f"{frm}|{direction}"
        m["edges"][k] = to
        m.setdefault("edge_meta", {})[k] = {"source": "observed", "conf": 1.0, "ts": time.time()}
        m["blocked"].pop(k, None)
        rev = OPP.get(str(direction).lower())
        rk = f"{to}|{rev}" if rev else ""
        if rk and (rk not in m["edges"] or m["edges"].get(rk) == frm):
            # 反向真实走过：这条反向边已经由行动证实，旧 blocked/stale/
            # unknown/candidate 都不能继续挡住它。
            # M17/R4 只处理了 candidate；M20d 补 stale/unknown/blocked，
            # 否则 `山庄大门|north` 会永久切断上半张图。
            m.setdefault("blocked", {}).pop(rk, None)
            if rk not in m["edges"]:
                m["edges"][rk] = frm
                m["edge_meta"][rk] = {"source": "reverse", "conf": 0.8, "ts": time.time()}
            else:
                em = m.setdefault("edge_meta", {}).setdefault(rk, {})
                if (em.get("candidate") or em.get("stale")
                        or str(em.get("source") or "") == "unknown"):
                    em.pop("stale", None)
                    em.update({"candidate": False, "source": "reverse",
                               "conf": max(float(em.get("conf") or 0.55), 0.8),
                               "ts": time.time(), "upgraded_at": time.time()})
    else:
        m["blocked"][f"{frm}|{direction}"] = time.strftime("%m-%d %H:%M")
    return m

def prune_bad_edges(m):
    """删掉没有方向或没有目标的边（R4 数据迁移用）；返回删除条数。"""
    edges = m.get("edges") or {}
    bad = [k for k, v in edges.items() if (not str(k).split("|", 1)[-1].strip()) or not str(v or "").strip()]
    for k in bad:
        edges.pop(k, None)
        (m.get("edge_meta") or {}).pop(k, None)
        (m.get("blocked") or {}).pop(k, None)
    return len(bad)


def mark_candidates(m):
    """给 llm/localmaps 猜的边打 candidate 标记（只标注，不改可用性）。"""
    n = 0
    for k, meta in (m.get("edge_meta") or {}).items():
        if str((meta or {}).get("source") or "") in ("llm", "localmaps"):
            if not meta.get("candidate"):
                meta["candidate"] = True
                n += 1
    return n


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

def split_room_identity(m, old, parts):
    """把一个同名房节点拆成多个带 key 的房间（纯迁移，不猜未给的事实）。

    parts: [{"key","name","desc","exits","edges":{dir:{"to","meta"}}}]
    返回 (new_map, report)。不写磁盘；调用方决定 dry-run/apply。
    """
    out = json.loads(json.dumps(m or {}))
    oldr = (out.get("rooms") or {}).pop(old, None)
    if oldr is None:
        return out, {"ok": False, "reason": "room not found", "old": old}
    OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
           "northeast": "southwest", "southwest": "northeast",
           "northwest": "southeast", "southeast": "northwest",
           "up": "down", "down": "up"}
    out.setdefault("edges", {})
    out.setdefault("edge_meta", {})
    out.setdefault("blocked", {})
    # 旧节点自己的边/封路先移除；反向边稍后按 parts 重定向。
    for k in list(out["edges"]):
        if str(k).split("|", 1)[0] == old:
            out["edges"].pop(k, None)
    for k in list(out["edge_meta"]):
        if str(k).split("|", 1)[0] == old:
            out["edge_meta"].pop(k, None)
    for k in list(out["blocked"]):
        if str(k).split("|", 1)[0] == old:
            out["blocked"].pop(k, None)

    rev_targets = {}
    for p in parts:
        key = str(p.get("key") or "").strip()
        if not key:
            continue
        room = dict(oldr)
        room.update({
            "name": str(p.get("name") or old),
            "desc": str(p.get("desc") or "")[:200],
            "exits": list(dict.fromkeys(p.get("exits") or [])),
            "visits": 0,
            "items": [],
            "npcs": [],
            "shop": [],
            "identity_migrated": True,
        })
        room.pop("last", None)
        out["rooms"][key] = room
        for d, spec in ((p.get("edges") or {}) or {}).items():
            if isinstance(spec, str):
                spec = {"to": spec}
            to = str((spec or {}).get("to") or "").strip()
            if not to:
                continue
            ek = f"{key}|{d}"
            out["edges"][ek] = to
            meta = (spec or {}).get("meta")
            if not isinstance(meta, dict):
                meta = {"source": "migration", "conf": 0.55, "candidate": True}
            out["edge_meta"][ek] = dict(meta, ts=time.time())
            rev = f"{to}|{OPP.get(d, '')}"
            if out["edges"].get(rev) == old:
                rev_targets.setdefault(rev, []).append(key)
    for rev, keys in rev_targets.items():
        uniq = list(dict.fromkeys(keys))
        out["edges"][rev] = uniq[0]
        meta = out["edge_meta"].setdefault(rev, {"source": "migration", "conf": 0.55})
        if len(uniq) > 1:
            meta["candidate"] = True
            meta["ambiguous_rooms"] = uniq
    # 其他房间若还有边指向旧节点，且没有匹配的反向 part，就清掉；
    # 不能让地图里留一个“指向已删除房间”的假边。
    orphans = [k for k, v in out["edges"].items() if v == old]
    for k in orphans:
        out["edges"].pop(k, None)
        out["edge_meta"].pop(k, None)
    return out, {"ok": True, "old": old, "new": [p.get("key") for p in parts],
                 "rooms": len(out["rooms"]), "edges": len(out["edges"]),
                 "removed_orphans": orphans}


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
        _key = re.search(r"\d{1,2}$", raw)
        out.append({"name": name, "label": raw,
                    "local_key": _key.group(0) if _key else "",
                    "x": (m.start() + m.end()) // 2, "start": m.start(), "end": m.end(), "y": 0})
    return out

def _between(line, a, b):
    return line[a:b]

def _clean_localmap(raw):
    lines = [l.rstrip("\n") for l in str(raw or "").splitlines()]
    clean = []
    for l in lines:
        if l.strip().startswith((">>>", ">")) or "【" in l and "】" in l: continue
        clean.append(l)
        if "图例" in l: break
    return clean


def _parse_localmap(raw, identity=False):
    """几何候选：identity=False 保持旧行为；True 保留 label/key/同名候选。

    只做行列几何，不判断“是不是同一间房”；身份由 LLM/证据层决定。
    """
    clean = _clean_localmap(raw)
    labels = []
    for y, l in enumerate(clean):
        for x in _labels(l): x["y"] = y; labels.append(x)

    groups = {}
    for x in labels:
        groups.setdefault(x["name"], []).append(x)

    key_of = {}
    rooms = {}
    if identity:
        for name, xs in groups.items():
            xs = sorted(xs, key=lambda z: (z["y"], z["x"]))
            for i, x in enumerate(xs, 1):
                key = name if len(xs) == 1 else f"{name}{i}"
                key_of[id(x)] = key
                rooms[key] = {"name": name, "label": x["label"],
                              "local_key": x["local_key"], "x": x["x"], "y": x["y"],
                              "first": "localmap", "visits": 0, "desc": "",
                              "items": [], "npcs": [], "exits": [],
                              "source": "localmaps", "conf": 0.5,
                              "candidate": True}
    else:
        # 兼容旧 API：按 name 去重；数字键不保留，供旧调用继续工作。
        byname = {}
        for x in labels: byname.setdefault(x["name"], x)
        rooms = {n: {"first": "localmap", "visits": 0, "desc": "", "items": [], "npcs": [],
                     "exits": [], "source": "localmaps", "conf": 0.5} for n in byname}
        for x in labels: key_of[id(x)] = x["name"]

    edges = {}
    def put(a, d, b):
        ka, kb = key_of[id(a)], key_of[id(b)]
        if ka == kb: return
        k = f"{ka}|{d}"
        if k not in edges: edges[k] = kb

    # 横向：同一行，中间只有连接符/空白
    for y in range(len(clean)):
        row = [x for x in labels if x["y"] == y]
        row.sort(key=lambda z: z["x"])
        for a, b in zip(row, row[1:]):
            seg = _between(clean[y], a["end"], b["start"])
            if not seg: continue
            if re.search(r"[─\-—]{1,}", seg) and not re.search(r"[\u4e00-\u9fa5]", seg):
                put(a, "east", b); put(b, "west", a)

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
        cands = []
        for b in below:
            cols = _cols_between(a, b)
            if not cols: continue
            cx = min(cols, key=lambda x: abs(x - a["x"]))
            inside = b["start"] - 1 <= cx <= b["end"] + 1
            dist = 0 if inside else min(abs(cx - b["start"]), abs(cx - b["end"]))
            cands.append((b["y"], dist, b["start"], b, cx))
        if not cands: continue
        ymin = min(c[0] for c in cands)
        same = [c for c in cands if c[0] == ymin]
        same.sort(key=lambda c: (c[1], c[2]))
        b = same[0][3]
        put(a, "south", b); put(b, "north", a)
    return {"rooms": rooms, "edges": edges}


def parse_localmap(raw):
    """兼容旧 API：按显示名合并；不要用它决定同名房身份。"""
    return _parse_localmap(raw, identity=False)


def parse_localmap_identity(raw):
    """A1.1 候选层：保留 localmap 数字键；同名房按位置给出候选后缀。

    只做几何候选，不写生产 map；最终身份由 LLM/证据层决定。
    """
    return _parse_localmap(raw, identity=True)

def _merge_localmap(parsed, source="localmaps", load_fn=None, save_fn=None):
    m = (load_fn or load)()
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
    (save_fn or save)(m)
    return {"rooms": len(parsed.get("rooms") or {}), "edges": len(parsed.get("edges") or {}), "source": source}

def learn_localmap(raw):
    """纯几何兜底：只补未知/不冲突的边。"""
    parsed = parse_localmap(raw)
    return _merge_localmap(parsed, source="geometry")


def merge_localmap(raw, source="localmaps", load_fn=None, save_fn=None):
    """把游戏画的 ASCII 地图并入她的世界模型。

    亲自走过的边（source=observed）优先；localmap 只补未知/低置信边。
    """
    parsed = parse_localmap(raw)
    return _merge_localmap(parsed, source=source, load_fn=load_fn, save_fn=save_fn)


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
