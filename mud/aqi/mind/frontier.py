"""探索前沿：哪条出口还没走过、哪个方向信息量最大。
人不是随机走，是往"没见过的地方"走（信息增益）。
"""
def exits(state, map_data):
    loc = state.get("location") or ""
    room = (map_data.get("rooms") or {}).get(loc) or {}
    exits = room.get("exits") or state.get("exits") or []
    edges = map_data.get("edges") or {}
    known = set()
    for k in edges:
        if k.startswith(loc + "|"): known.add(k.split("|", 1)[1])
    return [d for d in exits if d not in known]

def frontier(state, map_data):
    """返回 (未探索出口列表, 已探索比例提示)。"""
    e = exits(state, map_data)
    return e

def agenda(hour=None):
    """一天里的节奏：人不是每刻都在做同一件事。"""
    import time
    h = time.localtime().tm_hour if hour is None else hour
    if 6 <= h < 10:  return {"phase": "早上", "hint": "刚醒，先吃喝、看看四周，别急着赶路"}
    if 10 <= h < 17: return {"phase": "白天", "hint": "白天该进城、找活、见人；别在野地里耗"}
    if 17 <= h < 21: return {"phase": "傍晚", "hint": "天要黑了，往有人的地方走，准备过夜"}
    return {"phase": "夜里", "hint": "夜里不适合乱跑，找个能睡的地方"}
