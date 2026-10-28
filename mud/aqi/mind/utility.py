"""效用仲裁：所有动作都用同一种"效用"打分（游戏 AI 的 Utility AI）。
考虑项（consideration）各自 0~1，加权求和；习惯/意图/情绪/整备都只是不同的考虑项。
"""
import time

VERBS = {"north","south","east","west","northeast","northwest","southeast","southwest",
         "up","down","climb","fill","drink","eat","get","ask","look","jq","buy","sell","sleep","i","hp","sc","list",
         "score","skills","localmaps","lm","say","drop","examine","open","enter","out","sit","stand",
         "dazuo","tuna","wake", "follow", "knock", "wear", "remove", "bath", "kill", "fight", "practice", "learn", "search", "swim", "kneel", "bow", "join", "apprentice","give","put","team","skill"}
SURV = {"drink","fill","eat","get"}

def _v(cmd): return str(cmd or "").split()[0].lower() if str(cmd or "").strip() else ""
def _clamp(x): return max(0.0, min(1.0, x))
def _ratio(state, k):
    hp = state.get("hp_num") or {}
    v, m = hp.get(k), hp.get("max_" + k)
    return (v / m) if (v is not None and m) else None

def _curiosity(world): return _clamp((world.get("drives") or {}).get("好奇", 0))
def _sat(k):
    try:
        from aqi.mind import needs as _nd
        return _nd.satiation(k)
    except Exception:
        return 0.0

def _thirst(world): return _clamp((world.get("drives") or {}).get("口渴", 0) * (1 - 0.65 * _sat("water")))
def _hunger(world): return _clamp((world.get("drives") or {}).get("饥饿", 0) * (1 - 0.65 * _sat("food")))
def _tired(world): return _clamp((world.get("drives") or {}).get("困", 0) * (1 - 0.5 * _sat("sleep")))
def _social(world): return _clamp(max((world.get("drives") or {}).get("想说话", 0), (world.get("drives") or {}).get("关系", 0)))
def _money(world): return _clamp((world.get("drives") or {}).get("想挣钱", 0))

def _target(cmd):
    parts = str(cmd or "").split()
    if len(parts) < 2:
        return ""
    if parts[0].lower() == "ask" and "about" in parts:
        i = parts.index("about")
        return " ".join(parts[1:i]).strip()
    return parts[1].strip()


def _available(c, state, world):
    """动作的前置事实：只判可行/不可行，不删候选、不执行。"""
    v = _v(c.get("cmd"))
    if not v:
        return True
    loc = (state or {}).get("location") or ""
    target = _target(c.get("cmd"))
    tl = target.lower()
    try:
        if v == "drink":
            from aqi.body import containers
            cobj = containers.peek(target or "hulu") or {}
            lv = str(cobj.get("level") or "")
            if lv in ("空", "已空"):
                return False
        elif v in ("fill", "zhuang"):
            if (world or {}).get("water_here") != loc:
                return False
        elif v == "eat":
            inv = [str(x).lower() for x in ((state or {}).get("inventory") or [])]
            room = [str(x).lower() for x in ((state or {}).get("room_items") or (state or {}).get("items") or [])]
            if tl and not any(tl in x or x in tl for x in inv + room):
                return False
        elif v == "get":
            room = [str(x).lower() for x in ((state or {}).get("room_items") or (state or {}).get("items") or [])]
            if tl and not any(tl in x or x in tl for x in room):
                return False
        elif v == "ask":
            npcs = [str(x).lower() for x in ((state or {}).get("npcs") or [])]
            if tl and tl not in npcs:
                return False
        elif v in ("north", "south", "east", "west", "northeast", "northwest",
                   "southeast", "southwest", "up", "down", "n", "s", "e", "w"):
            ex = [str(x).lower() for x in ((state or {}).get("exits") or [])]
            if ex and v not in ex:
                return False
        elif v == "sleep":
            from aqi.mind import info
            if not info.bed_here(state):
                return False
    except Exception:
        return True
    return True


def considerations(c, state, world, ctx):
    v = _v(c.get("cmd"))
    kind = c.get("kind", "")
    cons = {}
    if not _available(c, state, world):
        cons["不可行"] = -2.0

    # 生存（权重最高）
    if v in ("drink", "fill"):
        _wr = _ratio(state, "water")
        cons["渴"] = _thirst(world) * 1.0 + (0.3 if (_wr is not None and _wr < 0.35) else 0)
    if v in ("eat",) or (v == "get" and "guo" in str(c.get("cmd")).lower()):
        _fr = _ratio(state, "food")
        cons["饿"] = _hunger(world) * 1.0 + (0.3 if (_fr is not None and _fr < 0.35) else 0)
    if kind == "move" and (c.get("need") == "food" or "野果" in str(c.get("why") or "")):
        cons["饿"] = _hunger(world) * 0.9
    if kind == "move" and (c.get("need") == "water" or "水" in str(c.get("why") or "")):
        cons["渴"] = _thirst(world) * 0.8
    if kind == "ask" and (c.get("need") == "water" or c.get("info") == "water_location"):
        cons["渴"] = max(cons.get("渴", 0), _thirst(world) * 0.7)
    if kind in ("ask", "get", "move") and (c.get("need") == "food" or c.get("info") == "food_location"):
        cons["饿"] = max(cons.get("饿", 0), _hunger(world) * 0.7)
    if v == "sleep":
        cons["困"] = _tired(world)
        try:
            from aqi.memory import skills as _sk
            _r = next((x for x in _sk._all() if x["cmd"] == "sleep"), None)
            if _r and _r["fail"] > _r["ok"]: cons["困"] *= 0.3
        except Exception:
            pass

    # 整备：在补给点没满，补给优先；未满时少走
    r = world.get("readiness") or {}
    _loc = state.get("location") or ""
    _at_w = bool(world.get("water_here")) and world.get("water_here") == _loc
    _at_f = bool(world.get("food_here")) and world.get("food_here") == _loc
    at_supply = _at_w or _at_f
    if r and not r.get("ready"):
        if v in SURV:
            _ok_here = (v in ("drink", "fill") and _at_w) or (v == "eat" and _at_f)
            cons["整备"] = 0.7 if _ok_here else 0.0
        elif v in VERBS and v not in SURV and kind == "move":
            cons["整备"] = -0.5 if at_supply else -0.1


    # 心情：低落时更想歇/看线索，高涨时更愿意走动
    try:
        from aqi.social import affect as _af
        _moodv = float((_af.current() or {}).get("valence") or 0)
        if _moodv < -0.25:
            if v in ("sleep",) or kind == "rest": cons["心情"] = 0.15
            if v == "jq": cons["心情"] = 0.10
            if kind == "move": cons["心情"] = -0.10
        elif _moodv > 0.3 and kind in ("move", "ask"):
            cons["心情"] = 0.08
    except Exception:
        pass
    # 社交 / 钱 / 任务
    if v == "ask": cons["社交"] = _social(world)
    if v in ("buy", "sell", "jq"): cons["钱"] = _money(world)
    q = world.get("quest") or {}
    if (v == "jq" or (q.get("has_task") and not q.get("finished")
                      and (c.get("why", "").find("任务") >= 0 or c.get("need") == "quest"))):
        cons["任务"] = 0.9 if q.get("has_task") else 0.4

    # 意图承诺 + 预期进展
    try:
        from aqi.mind import intentions as _I
        _it = _I.current()
        if _it:
            if _it.get("next") and v == _v(_it["next"]): cons["意图"] = 0.6
            from aqi.mind import outcome as _oc
            _pr = _oc.progress_toward(c.get("cmd"), state, world, _it)
            if _pr > 0.02: cons["进展"] = min(1.5, _pr * 3)
    except Exception:
        pass

    # 教训：这地方这类事别重试
    try:
        from aqi.memory import lessons as _ls
        n, why = _ls.warn(c.get("cmd"), state.get("location") or "")
        if n: cons["教训"] = -0.3 * min(3, n)
    except Exception:
        pass

    # 意图回访：搁了一阵的事，给点提醒权重
    try:
        from aqi.mind import intentions as _I
        _it = _I.current()
        if _it and time.time() - _it.get("last", 0) > 1800 and _it.get("next") and v == _v(_it["next"]):
            cons["回访"] = 0.25
    except Exception:
        pass

    # 稳态：候选的预期驱力下降，只加权，不执行
    try:
        from aqi.mind import homeostasis
        _h = homeostasis.reduction(c, state, world)
        if _h:
            cons["稳态"] = _h
    except Exception:
        pass

    # 习惯（来自角色卡）
    try:
        from aqi.mind import card as _card
        hab = " ".join((_card.load().get("grown") or {}).get("habits") or [])
        if hab and any(k in hab for k in ("补满", "灌满")) and v in ("fill", "drink"):
            cons["习惯"] = 0.3
    except Exception:
        pass

    # 未知：只给"这方向没走过/去得少"的信息，不替她算路
    try:
        from aqi.mind import explore as _ex
        _m = _ex.load_map()
        _here = state.get("location") or ""
        _stuck = _ex.stuck(state, world)
        if kind == "move" and _stuck:
            if v in (world.get("frontier") or []) or v in _ex.unexplored(_m, _here):
                cons["未知"] = 0.6 + 0.3 * _curiosity(world)
            else:
                _dst = (_m.get("edges") or {}).get(f"{_here}|{v}")
                cons["未知"] = 0.35 if (_dst and _ex.visits().get(_dst, 0) <= 1) else 0.1
        elif v in ("look", "ask") and _stuck:
            cons["未知"] = 0.3
    except Exception:
        pass

    # 求知：看面板/技能/地图/打听，没活干时更像人
    if v in ("score", "skills", "localmaps", "lm"):
        cons["求知"] = 0.35 if not (world.get("quest") or {}).get("has_task") else 0.15
    if v == "ask" and not (world.get("quest") or {}).get("has_task"):
        cons["求知"] = max(cons.get("求知", 0), 0.3)

    # 节奏
    phase = (world.get("agenda") or {}).get("phase")
    if phase == "白天" and (kind == "move" or v in ("ask", "jq", "buy")): cons["节奏"] = 0.1
    if phase == "夜里" and v == "sleep": cons["节奏"] = 0.2

    # 习惯：线索对上了，做起来更顺
    try:
        _h = world.get("habit") or {}
        if _h.get("cmd") and str(_h["cmd"]).lower() == str(c.get("cmd")).lower():
            cons["习惯"] = 0.3 * float(_h.get("strength") or 0)
    except Exception:
        pass

    # 重复代价
    recent = (world.get("recent_cmds") or [])[-6:]
    if recent.count(c.get("cmd")) >= 2: cons["重复"] = -0.12 * min(3, recent.count(c.get("cmd")))

    # 风险：见底时别做无关的事（睡觉/看状态不算无关）
    if r and not r.get("gate_ok") and v not in SURV and v not in ("sleep", "hp", "i", "look"):
        cons["风险"] = -0.4
    # 叙事身份：她看重的东西，给一点偏好
    try:
        from aqi.mind import narrative as _nar3
        cons = _nar3.value_weight(cons, world)
    except Exception:
        pass
    # 马斯洛：低层缺口大时，高层需求让位
    try:
        from aqi.mind import needs as _nd
        cons = _nd.weight_for(cons, world, state)
    except Exception:
        pass
    return cons

def _weights():
    try:
        from aqi.mind import card as _card
        return _card.weights()
    except Exception:
        return {}

def score(c, state, world):
    cons = considerations(c, state, world, None)
    w = _weights()
    total = sum(v * w.get(k, 1.0) for k, v in cons.items())
    return round(total, 3), cons

def rank(cands, state, world, k=6):
    out = []
    for c in cands:
        s, cons = score(c, state, world)
        out.append((s, c, cons))
    out.sort(key=lambda x: -x[0])
    return out[:k]

def explain(cons):
    return "，".join(f"{k}{v:+.1f}" for k, v in sorted(cons.items(), key=lambda x: -abs(x[1]))[:3])
