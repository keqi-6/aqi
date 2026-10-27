"""她的内在驱动：不是优先级常量，而是会随时间自然生长的需求。
每一项 0~1，越接近 1 越难忽视。人类的注意力就是被这些拉走的。
"""
import time

def _clamp(x): return max(0.0, min(1.0, x))

def compute(state, world, now=None):
    now = now or time.time()
    hp = state.get("hp_num", {}) or {}
    out = {}

    # 饥渴：由数值直接决定（源码：food<1 或 water<1 就不再恢复精/气）
    f, mf = hp.get("food"), hp.get("max_food")
    w, mw = hp.get("water"), hp.get("max_water")
    out["口渴"] = _clamp(1.0 - (w / mw if w is not None and mw else 1.0))
    out["饥饿"] = _clamp(1.0 - (f / mf if f is not None and mf else 1.0))

    # 疲倦：食物或饮水见底时，身体恢复受阻，累会累积
    blocked = (f is not None and f < 1) or (w is not None and w < 1)
    out["疲惫"] = 0.9 if blocked else 0.25

    # 好奇：多久没去过新的房间
    seen = world.get("rooms", {})
    known = len([r for r in seen if r != "未知"])
    last_new = world.get("last_new_room_ts", 0)
    out["好奇"] = _clamp((now - last_new) / 1800.0) if last_new else 0.6
    out["好奇"] = min(1.0, out["好奇"] + max(0.0, 0.3 - known * 0.03))

    # 社交：多久没跟人说话（游戏内或聊天）
    last_talk = world.get("last_talk_ts", 0)
    out["想说话"] = _clamp((now - last_talk) / 2400.0) if last_talk else 0.5

    # 困：按她的作息（上海时间），深夜自然犯困
    from datetime import datetime
    from zoneinfo import ZoneInfo
    hour = datetime.now(ZoneInfo("Asia/Shanghai")).hour
    if 23 <= hour or hour < 6:
        out["困"] = 0.85 if (hour >= 1 and hour < 5) else 0.6
    else:
        out["困"] = 0.1

    # 惦记：她自己说要做的、还没做的
    out["惦记事"] = 0.7 if world.get("objectives_pending") else 0.0
    return {k: round(v, 2) for k, v in out.items()}

def dominant(d):
    k = max(d, key=d.get)
    return k, d[k]
