"""资源链推理：目标 → 需要什么 → 有什么办法。
不调用模型：用已知地图/背包/知识做可行性判断。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json

def _map():
    try: return json.load(open(MUD + "/map.json", encoding="utf-8")).get("rooms", {})
    except Exception: return {}

def _kb(q, k=3):
    try:
        from aqi.memory import knowledge
        return [r["text"] for r in knowledge.search(q, k=k)]
    except Exception: return []

def _rooms_with(word):
    """她走过的、地上有某样东西的房间。"""
    out = []
    for name, info in _map().items():
        items = [str(x).lower() for x in (info.get("items") or [])]
        if any(word in i for i in items):
            out.append(name)
    return out

def means(goal, world):
    """返回 [{how, where, why, ready}]，按可行性排序。"""
    st = world.get("last_state", {}) or {}
    hp = st.get("hp_num") or {}
    inv = [str(x).lower() for x in (st.get("inventory") or [])]
    broke = bool(world.get("broke"))
    shop = world.get("shop") or []
    out = []

    if goal == "food":
        places = _rooms_with("ye guo") or _rooms_with("guo")
        if places:
            out.append({"how": "去捡野果", "where": places[0], "why": "免费，你走过那儿",
                        "ready": True})
        elif not broke:
            out.append({"how": "买吃的", "where": st.get("location"), "why": "店里有货",
                        "ready": bool(shop)})
        if broke:
            out.append({"how": "先挣点钱（卖东西或接任务）", "where": "", "why": "身上没钱",
                        "ready": bool(inv)})
        out.append({"how": "问人哪儿有吃的", "where": st.get("location"), "why": "本地人知道",
                    "ready": True})

    elif goal == "water":
        places = _kb("哪里有水 河边 溪水 井 未明谷", 3)
        where = ""
        for t in places:
            if "未明谷" in t:
                where = "未明谷（从缓坡 climb down 下去）"
                break
        out.append({"how": "去河边/溪边装水", "where": where, "why": "fill 需要水源",
                    "ready": bool(places)})
        out.append({"how": "买喝的", "where": st.get("location"), "why": "店里有酒水",
                    "ready": (not broke) and any("酒" in str(x) or "水" in str(x) for x in shop)})
        if broke: out.append({"how": "问人哪儿有水", "where": st.get("location"), "why": "没钱买", "ready": True})

    elif goal == "money":
        sellable = [i for i in inv if i not in ("hulu",)]
        out.append({"how": "把身上不用的东西卖掉", "where": st.get("location"),
                    "why": f"能卖：{','.join(sellable[:3]) or '暂时没东西'}",
                    "ready": bool(sellable)})
        out.append({"how": "打 jq 接任务挣报酬", "where": "", "why": "任务给钱/经验", "ready": True})
        out.append({"how": "捡东西再卖", "where": "", "why": "野果也能换钱", "ready": True})

    elif goal == "sleep":
        where = "柳秀山庄的厢房"
        try:
            if not any("厢房" in (k or "") for k in _kb("床 厢房 睡觉", 2)):
                where = ""
        except Exception:
            pass
        out.append({"how": "找客栈/厢房睡", "where": where, "why": "sleep 需要有床的房间", "ready": True})

    return out

def describe(goal, world):
    ms = means(goal, world)
    if not ms: return ""
    ready = [m for m in ms if m["ready"]]
    parts = []
    for m in (ready or ms)[:3]:
        w = f"（{m['where']}）" if m.get("where") else ""
        parts.append(f"{m['how']}{w}")
    return "；".join(parts)

if __name__ == "__main__":
    w = json.load(open(MUD + "/world.json"))
    for g in ("food", "water", "money", "sleep"):
        print(g, "->", describe(g, w))
