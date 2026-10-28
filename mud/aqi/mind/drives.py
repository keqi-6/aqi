"""她的内在需求：曲线按"人的感受"设计，不是线性。
- 饥渴：低于约三成才真正难受，越低越陡（饿到 0 会恐慌）
- 口渴比饥饿来得快
- 疲惫看精力/气血，而不是只看"饿着"
- 好奇随"多久没见过新地方"涨，进新房间就回落
"""
import math, time
from datetime import datetime
from zoneinfo import ZoneInfo

def _logistic(x, mid, k=0.12):
    return 1.0 / (1.0 + math.exp((x - mid) / k))

def _clamp(x): return max(0.0, min(1.0, x))

def compute(state, world, now=None):
    now = now or time.time()
    hp = state.get("hp_num") or {}
    out = {}

    f, mf = hp.get("food"), hp.get("max_food")
    w, mw = hp.get("water"), hp.get("max_water")
    rf = (f / mf) if (f is not None and mf) else 1.0
    rw = (w / mw) if (w is not None and mw) else 1.0

    # 口渴来得比饥饿早（mid 0.45 vs 0.35）
    out["口渴"] = _clamp(_logistic(rw, 0.45))
    out["饥饿"] = _clamp(_logistic(rf, 0.35))
    # 见底时恐慌感额外拉高
    if f is not None and f < 1: out["饥饿"] = 1.0
    if w is not None and w < 1: out["口渴"] = 1.0

    # 疲惫：精力/气血越低越累；饿了渴了会更累
    jl, mx = hp.get("jingli"), hp.get("max_jingli", 1) or 1
    qi, mq = hp.get("eff_qi", hp.get("qi")), hp.get("max_qi", 1) or 1
    jr = jl if jl is not None else mx
    qr = qi if qi is not None else mq
    tired = 1.0 - _clamp(jr / max(mx, 1))
    hurt = 1.0 - _clamp(qr / max(mq, 1))
    # 想挣钱：生存稳了、身上没钱时，市场才会"对她存在"
    broke = bool(world.get("broke"))
    safe = (rf > 0.6 and rw > 0.5)
    _q = 0.25 if (world.get("jq_hint") and safe) else 0.0
    out["想挣钱"] = _clamp(0.7 if (broke and safe) else (0.35 if broke else (0.35 if _q else 0.1)))
    # —— 内在需要（自我决定论：自主 / 胜任 / 关系）——
    now2 = now or time.time()
    # 自主：最近有没有按自己的意愿做事（跟随自己的打算/闲逛）
    last_choice = world.get("self_choice_ts", 0)
    out["自主"] = _clamp(0.35 + 0.5 * math.exp(-(now2 - last_choice) / 3600.0)) if last_choice else 0.35
    # 胜任：最近做成的比例（来自技能库）
    try:
        from aqi.memory import skills as _sk
        rows = [r for r in _sk._all() if r["ok"] + r["fail"] >= 2]
        ratio = (sum(r["ok"] for r in rows) / max(1, sum(r["ok"] + r["fail"] for r in rows))) if rows else 0.5
        _qd = int(world.get("quest_done") or 0)
        out["胜任"] = _clamp(0.2 + 0.8 * ratio + (0.15 if _qd else 0))
    except Exception:
        out["胜任"] = 0.4
    _qa = {}
    try:
        from aqi.core import runtime as _rt
        _qa = _rt.load("qq_activity", {})
    except Exception:
        pass
    _last_chat = max(_qa.get("last_in", 0), _qa.get("last_out", 0))
    if not _last_chat:
        try:
            import bus as _bus
            _rows = [m for m in _bus.recent(86400, "qq") if m.get("kind") in ("in", "out")]
            _last_chat = max([m.get("ts", 0) for m in _rows] or [0])
        except Exception:
            pass
    # 关系：最近有没有和人打交道（游戏或群聊）
    last_talk = max(world.get("last_talk_ts", 0) or 0, _last_chat)
    out["关系"] = _clamp(0.2 + 0.6 * math.exp(-(now2 - last_talk) / 7200.0)) if last_talk else 0.3

    # 意外：预期和现实落差大时，好奇和警觉都会升一点（主动推理）
    sur = float(world.get("last_surprise") or 0)
    age = now2 - float(world.get("last_surprise_ts") or 0)
    out["意外"] = _clamp(sur * math.exp(-age / 1800.0))
    out["好奇"] = _clamp(out.get("好奇", 0) + 0.5 * out["意外"])

    out["疲惫"] = _clamp(0.6 * tired + 0.4 * hurt + 0.25 * max(out["饥饿"], out["口渴"]))
    # 数值不可靠时以游戏状态文字为准（hp 框里的"疲倦"是她真实感受）
    if "疲倦" in (state.get("status_text") or ""):
        out["疲惫"] = max(out["疲惫"], 0.6)

    # 好奇：多久没见过新房间；见过的房间越多，越不容易满足
    # 这间房里还有没试过的出口 → "那边是什么"的拉力
    untried = state.get("untried_exits") or []
    pull = 0.35 if untried else 0.0
    last_new = world.get("last_new_room_ts", 0)
    hours = (now - last_new) / 3600.0 if last_new else 3.0
    out["好奇"] = _clamp((1 - math.exp(-hours / 1.5)) * 0.9 + pull + 0.5 * out.get("意外", 0))

    # 想说话：多久没跟人打交道（游戏里或聊天都算）
    _qa = {}
    try:
        from aqi.core import runtime as _rt
        _qa = _rt.load("qq_activity", {})
    except Exception:
        pass
    _last_chat = max(_qa.get("last_in", 0), _qa.get("last_out", 0))
    if not _last_chat:
        try:
            import bus as _bus
            _rows = [m for m in _bus.recent(86400, "qq") if m.get("kind") in ("in", "out")]
            _last_chat = max([m.get("ts", 0) for m in _rows] or [0])
        except Exception:
            pass
    last_talk = max(world.get("last_talk_ts", 0) or 0, world.get("last_chat_ts", 0) or 0, _last_chat)
    hrs_talk = (now - last_talk) / 3600.0 if last_talk else 2.0
    out["想说话"] = _clamp(1 - math.exp(-hrs_talk / 2.0)) * 0.85

    # 困：身体本身的疲惫 + 作息。
    # 游戏里"疲倦"是因为从来没睡过（sleep 需要 sleep_room，未明谷没有）
    stxt = state.get("status_text", "") or world.get("last_status_text", "") or ""
    body_tired = 0.0
    if "极度疲倦" in stxt: body_tired = 0.95
    elif "疲倦" in stxt:   body_tired = 0.7
    elif "受伤" in stxt or "重伤" in stxt: body_tired = 0.5
    hour = datetime.now(ZoneInfo("Asia/Shanghai")).hour
    night = 0.9 if (23 <= hour or hour < 6) else 0.05
    out["困"] = _clamp(max(body_tired, night * 0.8, tired * 0.55))

    out["惦记事"] = 0.7 if world.get("objectives_pending") else 0.0
    return {k: round(v, 2) for k, v in out.items()}

