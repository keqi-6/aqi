"""预测误差（主动推理的简化版）：她对每一步有预期，落差就是"意外"。
- 走：预期换房间；吃：预期饱食度升；喝：预期水升；拿：预期背包多东西
- 落差大 → 好奇/警觉上升，记忆更重要
"""
from aqi.body import effects

DIRS = {"north", "south", "east", "west", "up", "down",
        "northeast", "northwest", "southeast", "southwest",
        "n", "s", "e", "w", "u", "d"}

def _verb(cmd):
    return (str(cmd).split() or [""])[0].lower()

def surprise(cmd, before, after):
    """返回 0~1 的意外程度 + 一句说明。"""
    ch = effects.diff(before or {}, after or {})
    v = _verb(cmd); notes = []; score = 0.0

    if v in DIRS or str(cmd).lower().startswith("climb"):
        if "location" in ch:
            notes.append("走到了新地方")
        else:
            score += 0.5; notes.append("以为能走通，没动")
    elif v == "eat":
        if any(k in ch for k in ("food",)) or ch.get("gained"):
            notes.append("吃到了")
        else:
            score += 0.5; notes.append("以为能吃，没吃上")
    elif v == "drink":
        if "water" in ch:
            notes.append("喝到了")
        else:
            score += 0.4; notes.append("以为能喝，没喝到")
    elif v == "get":
        if ch.get("gained"):
            notes.append("拿到了东西")
        else:
            score += 0.4; notes.append("以为能拿，没有")
    elif v == "fill":
        if "water" in ch or ch.get("gained"):
            notes.append("装上了")
        else:
            score += 0.4; notes.append("以为能装，没装上")
    elif v == "ask":
        if ch:
            score += 0.2; notes.append("问了之后世界有点变化")
        else:
            notes.append("问了，没什么回应")
    else:
        if ch:
            score += 0.1

    # 意外的状态变化本身（没预期却变了）
    unexpected = [k for k in ch if k in ("location", "status") and v not in DIRS]
    if unexpected:
        score += 0.3; notes.append("状态意外变化")
    return min(1.0, score), "；".join(notes)

def update(world, cmd, before, after):
    """把这次意外记进 world，供驱动/记忆使用。

    只写有读者的三个键：drives.py:78-79 拿它算好奇/警觉、mind.py:255 进上下文、
    appraise.py:28 进评价。曾经的 surprise_stats 是累加计数器，全库没有读者；
    world 又是合并语义（brain.py:86 out.update(fresh)），落了盘就删不掉，
    于是每回合白加一次、白序列化一次（R#14）。
    """
    s, why = surprise(cmd, before, after)
    world["last_surprise"] = round(s, 2)
    world["last_surprise_why"] = why
    world["last_surprise_ts"] = __import__("time").time()
    return s, why
