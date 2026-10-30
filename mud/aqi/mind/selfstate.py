"""统一的"此刻的她"：一个心智，两个界面（江湖 / 群聊）。
把两边的工作记忆合成一份：在哪、在做什么、心里什么滋味、正打算什么、群里悬着什么。
不替任何一边做决定，只提供同一份"当下"。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.game.result import status_word

KEY = "selfstate"
FRESH_SCENE_S = 120
FRESH_BODY_S = 600


def _age_s(ts, now):
    try:
        return max(0, int(now - float(ts)))
    except Exception:
        return None


_WATER_RANK = {"confirmed": 3, "suspect": 2, "observed": 1, "npc": 0}


def _water_line(world=None, loc=""):
    """「水在哪」的唯一投影：亲见/亲手/听说三态分开，缺信息就承认缺。

    M11：以前只回房间名（"记得：未明谷"），what/source 全丢 → 她只能编出
    「谷里那口井」。现在把 what 和来源一起说出来。
    """
    world = world or {}
    loc = str(loc or "")
    _here = bool(world.get("water_here") and world.get("water_here") == loc)
    try:
        from aqi.mind import info as _info
        rows = _info.water_places() or []
    except Exception:
        rows = []
    if not rows:
        # 兼容旧路径（只有房间名、没有 what/来源）：说“记不清”，别给模型留白
        if _here:
            return "此处有水源"
        try:
            from aqi.mind import info as _info
            known = _info.known_water()
        except Exception:
            known = ""
        if known:
            return f"此处无水源；记得：{known}（记不清是什么水源）"
        return "此处水源未知" if not loc else "此处无水源，也没打听到哪有"
    def _rank(r):
        return (_WATER_RANK.get(str(r.get("source") or ""), 0), float(r.get("ts") or 0))

    # M16/P2-8：先看当前房间。站在溪边/桥头时不能再说“此处无水源”。
    cur = [r for r in rows if str(r.get("room") or "") == loc]
    if cur:
        best = max(cur, key=_rank)
        what = str(best.get("what") or "")
        src = str(best.get("source") or "")
        if src == "npc":
            return ("听说此处有水" + (f"（{what}）" if what else "")
                    + "，我没亲眼见过")
        label = "亲手试过" if src == "confirmed" else "亲眼看见"
        if what:
            tail = "" if best.get("fill_ok", True) else "，还没亲手灌成过"
            return f"此处有{what}（{label}{tail}）"
        return f"此处有水源（{label}，记不清是什么水源）"

    if _here:
        return "此处有水源"
    best = max(rows, key=_rank)
    room = str(best.get("room") or "")
    what = str(best.get("what") or "")
    src = str(best.get("source") or "")
    if src == "npc":
        return f"听说{room}有水" + (f"（{what}）" if what else "") + "，我没亲眼见过"
    label = "亲手试过" if src == "confirmed" else "亲眼看见"
    if what:
        return f"此处无水源；记得：{room}有{what}（{label}）"
    return f"此处无水源；记得：{room}（{label}，记不清是什么水源）"


def _fmt_items(items, counts=None):
    """把背包渲染成「名字×N」；数量 1 不写 ×1（不编数量）。"""
    counts = counts or {}
    out = []
    for it in list(items or [])[:8]:
        try:
            n = int((counts or {}).get(it) or 0)
        except Exception:
            n = 0
        out.append(f"{it}×{n}" if n > 1 else str(it))
    return out


def body_view(world=None, state=None, now=None):
    """身体/场景的唯一新鲜度真相。

    available：场景观测仍是当前（look_ok 不为 False，且 <=120s）。
    fresh：available 且水食也不旧（<=600s，未被限速/挂起）。
    stale：有位置但已过期；unavailable：没有位置/观测。
    """
    world = world or {}
    state = state or (world.get("last_state") or {})
    now = time.time() if now is None else now
    loc = str(state.get("location") or "")
    scene_ts = state.get("look_at") or state.get("observed_at") or world.get("last_observed_at")
    body_ts = state.get("hp_at") or state.get("body_at")
    look_age = _age_s(scene_ts, now)
    hp_age = _age_s(body_ts, now)
    look_ok = state.get("look_ok")
    available = bool(loc) and look_ok is not False and look_age is not None and look_age <= FRESH_SCENE_S
    body_ok = (hp_age is not None and hp_age <= FRESH_BODY_S
               and not state.get("hp_throttled") and not state.get("hp_pending"))
    fresh = bool(available and body_ok)
    source = "observed" if fresh else ("stale" if loc else "unavailable")
    return {"available": bool(available), "fresh": fresh, "source": source,
            "location": loc, "look_age_s": look_age, "hp_age_s": hp_age,
            "scene_age_s": look_age, "body_age_s": hp_age,
            "look_ok": look_ok, "water": (state.get("hp_num") or {}).get("water"),
            "food": (state.get("hp_num") or {}).get("food")}


def build_view(world=None, state=None, group="", surface="mud", now=None):
    """SelfView：一个只读模型，身体/场景/社交/承诺都带年龄。

    surface 决定社交可见性：mud 不读 QQ；qq:private 才读私聊桶。
    """
    world = world or {}
    state = state or (world.get("last_state") or {})
    now = time.time() if now is None else now
    loc = state.get("location") or ""
    hp = state.get("hp_num") or {}

    def _age_min(ts):
        try:
            return max(0, int((now - float(ts)) / 60))
        except Exception:
            return None

    body_ts = state.get("hp_at") or state.get("body_at")
    scene_ts = state.get("look_at") or state.get("observed_at") or world.get("last_observed_at")
    body_age = _age_min(body_ts) if body_ts else None
    scene_age = _age_min(scene_ts) if scene_ts else None
    hulu = ""
    try:
        from aqi.body import containers as _ct
        _h = _ct.peek("hulu") or {}
        hulu = str(_h.get("level") or "")
    except Exception:
        pass
    water_note = _water_line(world, loc)

    bv = body_view(world, state, now=now)
    view = {
        "updated": now, "surface": surface,
        "body": {"location": loc, "water": hp.get("water"), "food": hp.get("food"),
                 "hulu": hulu, "water_note": water_note,
                 "items": _fmt_items(state.get("inventory"), state.get("inventory_counts")),
                 "body_age_min": body_age, "scene_age_min": scene_age,
                 "available": bv["available"], "fresh": bv["fresh"],
                 "source": bv["source"], "look_age_s": bv["look_age_s"],
                 "hp_age_s": bv["hp_age_s"],
                 # 限速失败也是“旧水食”，不能因为距上次成功不足 10 分钟就当成现在
                 "stale": bool(state.get("hp_throttled") or state.get("hp_pending")
                               or body_age is None or body_age >= 10)},
        "commitments": [], "social": {}, "plans": None, "mood": "", "focus": "",
    }
    try:
        from aqi.social import commitments as _cm
        for c in _cm.open_items()[:5]:
            view["commitments"].append({"what": c.get("what") or "",
                                        "age_min": _age_min(c.get("ts"))})
    except Exception:
        pass
    if str(surface).startswith("qq"):
        g = str(group or "")
        private = (surface == "qq:private")
        summ = ""
        try:
            from aqi.social import qq_mind
            if g or private:
                summ = qq_mind.summary(g)
        except Exception:
            pass
        view["social"] = {"group": g, "summary": summ, "private": private, "people": []}
        try:
            from aqi.social import people as _pp
            view["social"]["people"] = _pp.top(3)
        except Exception:
            pass
    try:
        from aqi.mind import intentions as _it
        cur = _it.current()
        view["plans"] = ({"goal": cur["goal"], "next": cur.get("next", "")} if cur else None)
    except Exception:
        pass
    try:
        from aqi.social import affect as _af
        view["mood"] = _af.tone()
    except Exception:
        pass
    if loc:
        view["focus"] = "游戏：" + loc
    elif view["plans"]:
        view["focus"] = "自己：" + view["plans"]["goal"]
    elif view["social"].get("summary"):
        view["focus"] = "群里：" + view["social"]["summary"][:40]
    return view


def _did_line(world, n=3):
    """「刚做」只读逐命令结果；没有结果时才退回旧 log（兼容旧测试/旧数据）。

    M15/P0-3：world.log 是“计划文本 + 批次 ok”，会把失败的 fill 说成刚做成；
    逐命令 last_command_results 才有 ok/loc。
    M19a：不能只取最后一条；最后一条 look 成功时，前一条 south 未知会被吃掉。
    """
    rows = [r for r in ((world or {}).get("last_command_results") or [])
            if isinstance(r, dict) and r.get("cmd")]
    if rows:
        parts = []
        for r in rows[-int(n):]:
            loc = str(r.get("loc") or "")
            cmd = str(r.get("cmd") or "")
            parts.append((f"{loc}：" if loc else "") + cmd + " " + status_word(r))
        return "；".join(parts)
    _log = (world or {}).get("log") or []
    if _log:
        last = _log[-1]
        return f"{last.get('t','')} {str(last.get('task') or '')[:40]}".strip()
    return ""


def tick(world=None, state=None, group=""):
    world = world or {}; state = state or (world.get("last_state") or {})
    loc = state.get("location") or ""
    hp = state.get("hp_num") or {}
    out = {"updated": time.time()}
    # 游戏界面
    _q = world.get("quest") or {}
    _hulu = ""
    try:
        from aqi.body import containers as _ct
        _h = _ct.peek("hulu") or {}
        _hulu = str(_h.get("level") or "")
    except Exception:
        pass
    _water_note = _water_line(world, loc)
    out["mud"] = {"在": loc, "水": hp.get("water"), "食物": hp.get("food"),
                  "葫芦": _hulu, "水源": _water_note,
                  "任务": _q.get("name", ""),
                  "任务提示": str(world.get("jq_hint") or "")[:80],
                  "任务动作": str(_q.get("action") or "")[:40],
                  "刚做": _did_line(world),
                  "正想去": (world.get("nav") or {}).get("need", ""),
                  # M3/M9：背包是 last_state 的既有事实，数量来自 raw 的 ×N
                  "带着": _fmt_items(state.get("inventory"), state.get("inventory_counts")),
                  # M10：任务要求与「游戏是否确认完成」并列，是否达成由模型判断，不写死
                  "任务要求": str(_q.get("raw") or world.get("jq_hint") or "")[:100]}
    if _q.get("has_task"):
        out["mud"]["任务确认"] = "已完成" if _q.get("finished") else "游戏还没说完成"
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
    out["mud"]["水食旧"] = bool(state.get("hp_throttled") or state.get("hp_pending")
                               or _body_age is None or _body_age >= 10)
    _bv = body_view(world, state, now=time.time())
    # 场景新鲜只看 available；水食新鲜是另一个维度（fresh）。
    out["mud"]["场景新鲜"] = bool(_bv["available"])
    out["mud"]["身体可用"] = bool(_bv["available"])
    out["mud"]["场景来源"] = "observed" if _bv["available"] else _bv["source"]
    # 能动不能动：预算用尽是规格内暂停，说出来，免得她答应马上起身（M3b）
    try:
        from aqi.core import presence as _pres
        _cy = _pres.cycle_state()
        if _pres.cycle_verdict(_cy.get("ok"), _cy.get("reason", "")) == "paused":
            out["mud"]["能动"] = False
            out["mud"]["动不了原因"] = "今日预算已用完"
    except Exception:
        pass
    # 群聊界面：只有明确公开群才读；空串/private: 不读，防止私聊进游戏状态
    try:
        _g = str(group or "")
        if _g and not _g.startswith("private:"):
            from aqi.social import qq_mind
            _qsum = qq_mind.summary(_g)
            out["qq"] = _qsum
            _by = dict((load() or {}).get("qq_by") or {})
            _by[_g] = _qsum
            out["qq_by"] = dict(list(_by.items())[-12:])
            out["qq_key"] = _g
        else:
            out["qq"] = ""
            out["qq_key"] = ""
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
    try:
        _surface = ("qq:private" if str(group or "").startswith("private:")
                    else "qq:group")
        out["view"] = build_view(world, state, group=group, surface=_surface,
                                 now=out.get("updated"))
    except Exception:
        out["view"] = {}
    runtime.save(KEY, out)
    return out

def load():
    return runtime.load(KEY, {})

def brief(surface="qq", group=""):
    d = load()
    if not d: return ""
    parts = []
    if d.get("焦点"): parts.append("此刻：" + d["焦点"])
    if d.get("打算"):
        _p = d["打算"] or {}
        _line = "正在做：" + str(_p.get("目标") or "")
        if _p.get("下一步"):
            _line += "（下一步：" + str(_p["下一步"]) + "）"
        parts.append(_line)
    m = d.get("mud") or {}
    if m.get("在"):
        _line = f"身体在{m['在']}（江湖；水{m.get('水')}/食物{m.get('食物')}）"
        if m.get("葫芦"): _line += f"；葫芦：{m['葫芦']}"
        if m.get("水源"): _line += f"；水源：{m['水源']}"
        if m.get("任务"): _line += f"；手头任务：{m['任务']}"
        if m.get("任务提示"): _line += f"；任务提示：{m['任务提示']}"
        if m.get("任务要求") and m.get("任务要求") != m.get("任务提示"):
            _line += f"；任务要求：{m['任务要求']}"
        if m.get("任务确认"): _line += f"；任务确认：{m['任务确认']}"
        if m.get("刚做"): _line += f"；刚在游戏里：{m['刚做']}"
        if m.get("正想去"): _line += f"；正想去：{m['正想去']}"
        if m.get("观测"): _line += f"；场景观测：{m['观测']}"
        if m.get("水食旧"):
            _line += f"；水食是上次看到的（{m.get('身体观测') or '时间未知'}）"
        if m.get("带着"):
            _line += "；带着：" + "、".join(str(x) for x in list(m["带着"])[:8])
        if m.get("能动") is False:
            _line += "；身体能动：否（" + str(m.get("动不了原因") or "现在动不了") + "）"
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
    v = d.get("view") or {}
    return {"where": m.get("在"), "task": m.get("任务"), "task_hint": m.get("任务提示"),
            "last_action": m.get("刚做"), "focus": d.get("焦点"), "hulu": m.get("葫芦"),
            "water": m.get("水源"),
            "commitments": d.get("承诺") or [], "mood": d.get("心情"),
            "updated": d.get("updated"),
            "view": v, "body": v.get("body"), "social": v.get("social"),
            "commitments_detail": v.get("commitments")}
