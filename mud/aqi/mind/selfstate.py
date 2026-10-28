"""统一的"此刻的她"：一个心智，两个界面（江湖 / 群聊）。
把两边的工作记忆合成一份：在哪、在做什么、心里什么滋味、正打算什么、群里悬着什么。
不替任何一边做决定，只提供同一份"当下"。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "selfstate"

def tick(world=None, state=None, group="987654321"):
    world = world or {}; state = state or (world.get("last_state") or {})
    loc = state.get("location") or ""
    hp = state.get("hp_num") or {}
    out = {"updated": time.time()}
    # 游戏界面
    _q = world.get("quest") or {}
    _log = (world.get("log") or [])
    _last = _log[-1] if _log else {}
    _hulu = ""
    try:
        from aqi.body import containers as _ct
        _h = _ct.peek("hulu") or {}
        _hulu = str(_h.get("level") or "")
    except Exception:
        pass
    _water_note = ""
    try:
        from aqi.mind import info as _info
        _known = _info.known_water()
        _here = world.get("water_here")
        if _here and _here == loc: _water_note = "此处有水源"
        elif _known: _water_note = "此处无水源；记得：" + str(_known)[:16]
        else: _water_note = "此处水源未知"
    except Exception:
        pass
    out["mud"] = {"在": loc, "水": hp.get("water"), "食物": hp.get("food"),
                  "葫芦": _hulu, "水源": _water_note,
                  "任务": _q.get("name", ""),
                  "任务提示": str(world.get("jq_hint") or "")[:80],
                  "任务动作": str(_q.get("action") or "")[:40],
                  "刚做": (f"{_last.get('t','')} {str(_last.get('task') or '')[:40]}".strip() if _last else ""),
                  "正想去": (world.get("nav") or {}).get("need", "")}
    _obs = state.get("look_at") or state.get("observed_at") or world.get("last_observed_at")
    if _obs:
        try:
            _age = max(0, int((time.time() - float(_obs)) / 60))
            out["mud"]["观测"] = "刚刚" if _age < 1 else f"{_age}分钟前"
        except Exception:
            pass
    # 身体数值有自己的时间：场景新 ≠ 水食新
    _body_ts = state.get("hp_at") or state.get("body_at")
    _body_age = None
    if _body_ts:
        try:
            _body_age = max(0, int((time.time() - float(_body_ts)) / 60))
        except Exception:
            _body_age = None
    out["mud"]["身体观测"] = ("未知" if _body_age is None
                             else ("刚刚" if _body_age < 1 else f"{_body_age}分钟前"))
    out["mud"]["水食旧"] = bool(_body_age is None or _body_age >= 10)
    # 群聊界面
    try:
        from aqi.social import qq_mind
        _qsum = qq_mind.summary(group)
        out["qq"] = _qsum
        _by = dict((load() or {}).get("qq_by") or {})
        _by[str(group)] = _qsum
        out["qq_by"] = dict(list(_by.items())[-12:])
        out["qq_key"] = str(group)
    except Exception:
        out["qq"] = ""
    # 心里
    try:
        from aqi.social import affect
        out["心情"] = affect.tone()
    except Exception:
        out["心情"] = ""
    try:
        from aqi.mind import inner
        out["刚才在想"] = inner.recent(2)
    except Exception:
        out["刚才在想"] = []
    try:
        from aqi.mind import intentions
        it = intentions.current()
        out["打算"] = {"目标": it["goal"], "下一步": it.get("next", "")} if it else None
    except Exception:
        out["打算"] = None
    try:
        from aqi.social import commitments as _cm
        out["承诺"] = [x.get("what") for x in _cm.open_items()[:3]]
    except Exception:
        out["承诺"] = []
    # 焦点：身体所在优先；群聊只是屏幕里的背景
    focus = ""
    if loc:
        focus = "游戏：" + loc
    elif out.get("打算"):
        focus = "自己：" + out["打算"]["目标"]
    elif out["qq"]:
        focus = "群里：" + out["qq"][:40]
    out["焦点"] = focus
    runtime.save(KEY, out)
    return out

def load():
    return runtime.load(KEY, {})

def brief(surface="qq", group=""):
    d = load()
    if not d: return ""
    parts = []
    if d.get("焦点"): parts.append("此刻：" + d["焦点"])
    m = d.get("mud") or {}
    if m.get("在"):
        _line = f"身体在{m['在']}（江湖；水{m.get('水')}/食物{m.get('食物')}）"
        if m.get("葫芦"): _line += f"；葫芦：{m['葫芦']}"
        if m.get("水源"): _line += f"；水源：{m['水源']}"
        if m.get("任务"): _line += f"；手头任务：{m['任务']}"
        if m.get("任务提示"): _line += f"；任务提示：{m['任务提示']}"
        if m.get("刚做"): _line += f"；刚在游戏里：{m['刚做']}"
        if m.get("正想去"): _line += f"；正想去：{m['正想去']}"
        if m.get("观测"): _line += f"；场景观测：{m['观测']}"
        if m.get("水食旧"):
            _line += f"；水食是上次看到的（{m.get('身体观测') or '时间未知'}）"
        parts.append(_line)
    _qshow = d.get("qq") or ""
    if group:
        _qshow = ((d.get("qq_by") or {}).get(str(group)) or _qshow)
    if _qshow and not str(surface).startswith("private"):
        parts.append("QQ 最近（不一定此刻）：" + _qshow[:80])
    if d.get("心情"): parts.append(d["心情"])
    try:
        from aqi.mind import narrative as _nar2
        _n = _nar2.brief()
        if _n: parts.append(_n)
    except Exception:
        pass
    try:
        from aqi.mind import workspace as _ws3
        _bs = _ws3.broadcast()
        if _bs:
            parts.append("此刻注意：" + "；".join(f"[{x.get('channel','')}] {str(x.get('text') or '')[:30]}" for x in _bs[:3]))
    except Exception:
        pass
    if d.get("承诺"): parts.append("答应过：" + "；".join(str(x) for x in d["承诺"][:3]))
    if d.get("刚才在想"): parts.append("刚想：" + "；".join(d["刚才在想"]))
    try:
        from aqi.mind import jqexp as _jq
        if _jq.note(): parts.append(_jq.note())
    except Exception:
        pass
    return "；".join(parts)

if __name__ == "__main__":
    print(brief())


def recent_game(n=3, seconds=1800):
    """游戏侧刚发生的事：给 QQ 侧回答“近况”用。"""
    try:
        import bus
        rows = [m for m in bus.recent(seconds, "mud")
                if m.get("kind") in ("act", "quest_done", "notice", "quest", "reward") and str(m.get("text") or "").strip()]
    except Exception:
        return []
    out, seen = [], set()
    for m in reversed(rows):
        t = str(m.get("text") or "")
        k = t[:40]
        if k in seen: continue
        seen.add(k)
        age = max(0, (time.time() - float(m.get("ts") or 0)) / 60)
        out.append({"t": m.get("t") or "", "text": t[:100],
                    "age": ("刚刚" if age < 1 else f"{int(age)}分钟前")})
        if len(out) >= n: break
    return out


def now():
    """当前自我（给访谈/评估用）：只读，不写。"""
    d = load()
    m = d.get("mud") or {}
    return {"where": m.get("在"), "task": m.get("任务"), "task_hint": m.get("任务提示"),
            "last_action": m.get("刚做"), "focus": d.get("焦点"), "hulu": m.get("葫芦"),
            "water": m.get("水源"),
            "commitments": d.get("承诺") or [], "mood": d.get("心情"),
            "updated": d.get("updated")}
