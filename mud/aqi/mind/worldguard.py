"""语义世界裁判：判断一句话是否在要求另一个世界里的动作。"""
from aqi.core.worlds import world_of_action

def boundary_check(text, surface="qq"):
    t = str(text or "").strip()
    if not t:
        return {"violation": False, "reason": ""}
    try:
        from aqi.mind import understand
        r = understand.parse("world", t, {}, {})
        if r:
            _need = bool(r.get("needs_game_action"))
            _act = str(r.get("speech_act") or "statement").lower()
            _tgt = str(r.get("target") or "none").lower()
            bad = bool(surface == "qq" and _need and _tgt != "self" and _act in ("question", "request"))
            return {"violation": bad, "world": r.get("world"), "speech_act": _act,
                    "target": _tgt, "reason": r.get("reason") or "", "source": "llm"}
    except Exception:
        pass
    w = world_of_action(t)
    return {"violation": bool(w and w != surface), "world": w, "reason": "动作动词与当前界面不符", "source": "fallback"}
