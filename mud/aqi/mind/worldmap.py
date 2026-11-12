"""兼容层：地图核心在 aqi.world.map；这里保留语义解析与 belief 副作用。

注意：本模块 re-export 的名字是**对外 API**，调用方以 `worldmap.record_move(...)`
这种属性形式使用（learning.py:240、plugins/worldmap_memory/main.py:17、
context.py:10、context_learning.py:100）。只按本文件的 Name 用法判定"未使用
import"会把它们误删——AST 的 Name 检测看不见 `x.y` 形式的跨模块调用。
"""
import re
from aqi.world.map import (
    load, save, record_move, known, get_shop, record_shop, summary,
    parse_localmap, _merge_localmap,
)
from aqi.world import map as _core

def observe_room(localmap_raw, look, known=None, llm=None, timeout=60):
    """A1.2：LLM 读完整 localmap + 当前 look，提房间键；程序只校验。

    - 不调用真实模型时由测试注入 llm；
    - evidence 必须逐字出现在 localmap/look 里；
    - key 与已知 key 冲突（同名房除外）就拒绝；
    - 失败返回 []，不猜、不写状态。
    """
    import json
    raw = str(localmap_raw or "")
    look = look or {}
    name = str(look.get("room") or look.get("location") or "").strip()
    desc = str(look.get("desc") or look.get("screen") or look.get("raw") or "")
    exits = list(look.get("exits") or [])
    if not raw or not name:
        return []
    known = {str(k): str(v) for k, v in (known or {}).items()}
    system = (
        "你是阿栖的感知层。只根据给定游戏回显理解，不补设定。\n"
        f"任务：只看当前显示名“{name}”。它在整张 ASCII 地图里可能出现多次；"
        "每次出现都要单独列出，绝对不要合并。其他房间不要输出。"
        "为每个出现位置提一个稳定、可读的键：唯一房间用原名，同名房用"
        "“房间名+1/2”这样的短后缀。已知键必须原样复用，不要改名。\n"
        "evidence 必须逐字引用 raw 中包含相邻关系的整行片段（例如 “铁匠铺8─集镇小道─杂货铺9”），"
        "不能只写房间名。\n"
        "只输出 JSON：{\"rooms\":[{\"name\":\"...\",\"key\":\"...\","
        "\"evidence\":\"raw 原文\",\"desc_marker\":\"...\",\"exits\":[...]}]}，不要解释。"
    )
    user = json.dumps({"target_name": name,
                       "localmap": raw[:3000],
                       "look": {"room": name, "desc": desc, "exits": exits},
                       "known_keys": known}, ensure_ascii=False)
    try:
        if llm is None:
            from aqi.core import llmcfg
            llm = llmcfg.ask_system
        out = llm(system, user, temp=0, max_tokens=900,
                  module="room_identity", timeout=timeout, side="chat")
        i, j = out.find("{"), out.rfind("}")
        if i < 0 or j <= i:
            return []
        d = json.loads(out[i:j + 1])
    except Exception:
        return []
    rows = d.get("rooms") or d.get("occurrences") or []
    evidence_text = raw + "\n" + desc
    expected = sum(1 for line in raw.splitlines()
                   if name in line and "【" not in line
                   and not line.strip().startswith((">>>", ">")))
    seen = set()
    got = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        rn = str(r.get("name") or "").strip()
        key = str(r.get("key") or "").strip()
        ev = str(r.get("evidence") or "").strip()
        if rn != name or not key or not ev:
            continue
        if key in seen:
            continue
        if key in known and known[key] != rn:
            continue
        # key 只能是房间名本身，或“房间名+1~3 个字符”的短后缀；
        # 拒绝把整串邻接关系塞进 key（15:33 真实模型这样干过）。
        if not (key == rn or (key.startswith(rn) and len(key) <= len(rn) + 3)):
            continue
        # 只写“集镇小道”这种裸名字不算证据；必须引用相邻关系/描述片段。
        if len(ev) < 8 or ev == rn:
            continue
        if ev not in evidence_text:
            continue
        seen.add(key)
        got.append({"name": rn, "key": key, "evidence": ev,
                    "desc_marker": str(r.get("desc_marker") or "")[:80],
                    "exits": [str(x) for x in (r.get("exits") or []) if str(x).strip()][:12]})
    # 图上同名出现多次，模型只给一条 → 不猜哪条，整体标 unknown。
    if expected >= 2 and len(got) < 2:
        return []
    return got


def _norm_room_text(text):
    return "".join(str(text or "").split())[:160]


def bind_room(st, map_data=None, localmap_raw="", llm=None):
    """把当前 look 绑定到 map 里已有的 room_key。

    唯一候选：直接绑；同名候选：先按 desc/exits 事实匹配，
    匹配不到才让 LLM 提 key；LLM key 必须在候选里，否则标 ambiguous。
    不写 map、不调 MUD。
    """
    out = dict(st or {})
    name = str(out.get("location") or out.get("room") or "").strip()
    if not name:
        return out
    m = map_data if map_data is not None else load()
    cands = {k: r for k, r in ((m or {}).get("rooms") or {}).items()
             if str((r or {}).get("name") or k) == name}
    if not cands:
        return out
    if len(cands) == 1:
        key = next(iter(cands))
        out["room_key"] = key
        out["room_name"] = name
        if key != name:
            out["location"] = key
        return out

    desc = _norm_room_text(out.get("desc") or out.get("screen") or "")
    exits = {str(x) for x in (out.get("exits") or []) if str(x).strip()}
    matches = []
    for key, r in cands.items():
        rdesc = _norm_room_text((r or {}).get("desc") or "")
        rex = {str(x) for x in ((r or {}).get("exits") or [])}
        if desc and rdesc and (desc in rdesc or rdesc in desc):
            matches.append(key)
        elif exits and rex and exits == rex:
            matches.append(key)
    if len(matches) == 1:
        key = matches[0]
        out["room_key"] = key
        out["room_name"] = name
        out["location"] = key
        return out

    if localmap_raw:
        obs = observe_room(localmap_raw,
                           {"room": name, "desc": desc, "exits": sorted(exits)},
                           known={k: name for k in cands}, llm=llm)
        for o in obs:
            if o.get("name") == name and o.get("key") in cands:
                out["room_key"] = o["key"]
                out["room_name"] = name
                out["location"] = o["key"]
                out["room_evidence"] = o.get("evidence", "")
                return out

    out["room_ambiguous"] = True
    return out


def see_room(m, name, desc="", exits=None, items=None, npcs=None):
    try:
        from aqi.mind import belief as _b
        _b.observe("room", name); _b.note_landmark(name)
        for n in (npcs or []): _b.observe("npc", n)
    except Exception:
        pass
    return _core.see_room(m, name, desc, exits, items, npcs)

def learn_localmap(raw, semantic=True):
    """合并 localmaps：优先理解层，失败退几何；只补未知/不冲突的边。"""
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
                return _merge_localmap({"rooms": rooms, "edges": edges}, source="llm",
                                       load_fn=load, save_fn=save)
        except Exception:
            pass
    return _core.learn_localmap(raw)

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
