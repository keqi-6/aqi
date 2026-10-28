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
    out["mud"] = {"在": loc, "水": hp.get("water"), "食物": hp.get("food"),
                  "任务": (world.get("quest") or {}).get("name", ""),
                  "正想去": (world.get("nav") or {}).get("need", "")}
    # 群聊界面
    try:
        from aqi.social import qq_mind
        out["qq"] = qq_mind.summary(group)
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
    # 焦点：群里悬着的问题 > 打算 > 游戏需求
    focus = ""
    if out["qq"] and "悬着" in out["qq"]:
        focus = "群里：" + out["qq"].split("悬着：", 1)[-1][:40]
    elif out.get("打算"):
        focus = "自己：" + out["打算"]["目标"]
    elif loc:
        focus = "游戏：" + loc
    out["焦点"] = focus
    runtime.save(KEY, out)
    return out

def load():
    return runtime.load(KEY, {})

def brief():
    d = load()
    if not d: return ""
    parts = []
    if d.get("焦点"): parts.append("此刻：" + d["焦点"])
    m = d.get("mud") or {}
    if m.get("在"): parts.append(f"身体在{m['在']}（江湖；水{m.get('水')}/食物{m.get('食物')}）")
    if d.get("qq"): parts.append("QQ 最近（不一定此刻）：" + d["qq"][:80])
    if d.get("心情"): parts.append(d["心情"])
    try:
        from aqi.mind import narrative as _nar2
        _n = _nar2.brief()
        if _n: parts.append(_n)
    except Exception:
        pass
    try:
        from aqi.mind import workspace as _ws3
        _f = _ws3.focus()
        if _f: parts.append("此刻注意：" + str(_f.get("text") or "")[:40])
    except Exception:
        pass
    if d.get("刚才在想"): parts.append("刚想：" + "；".join(d["刚才在想"]))
    try:
        from aqi.mind import jqexp as _jq
        if _jq.note(): parts.append(_jq.note())
    except Exception:
        pass
    return "；".join(parts)

if __name__ == "__main__":
    print(brief())
