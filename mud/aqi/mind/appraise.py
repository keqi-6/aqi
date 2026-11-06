"""评价（appraisal）：事件先被理解成"对我意味着什么"，再决定情绪与下一步。
维度参考 OCC/Lazarus：相关性、一致性、能动性、确定性、新颖性。
情绪映射到 Panksepp 系统：seeking/play/care/panic/fear/rage。
"""
import sys

STOP = set("的了是在我你他她它们这那有和与就不都也还很更最一个些什么怎么可以没有")

def _rel(text, world):
    """这件事跟当前意图/需求的关联度（0~1）。"""
    t = set(str(text or "")) - STOP
    if not t: return 0.15
    rel = 0.0
    try:
        from aqi.mind import intentions as I
        it = I.current()
        g = set(str((it or {}).get("goal") or "")) - STOP
        if g: rel = min(1.0, len(t & g) / max(1, len(g)) * 1.4)
    except Exception:
        pass
    d = (world or {}).get("drives") or {}
    need = max([float(v) for v in d.values()] or [0.0])
    return max(rel, need)

def snapshot(what, world):
    """在动作记录边界固定评价输入；恢复不再读取当前意图。"""
    return {"relevance": _rel(what, world),
            "surprise": float((world or {}).get("last_surprise") or 0),
            "quest_finished": bool((world or {}).get("quest", {}).get("finished"))}


def outcome(ok, what, out, state, world, cmds=None, source="mud", frozen=None):
    inputs = snapshot(what, world) if frozen is None else frozen
    rel = float(inputs["relevance"])
    surprise = float(inputs["surprise"])
    agency = "self" if cmds else "world"
    dims = {"相关": round(rel, 2), "一致": 1.0 if ok else -1.0,
            "能动": agency, "确定": 0.7 if ok else 0.35, "新颖": round(surprise, 2)}
    emo = {}
    if ok and rel > 0.2:
        emo["play"] = 0.03 + 0.05 * rel
        emo["seeking"] = 0.02 + 0.03 * rel
        if inputs["quest_finished"]: emo["play"] = emo.get("play", 0) + 0.1
    if not ok and rel > 0.2:
        if agency == "self": emo["rage"] = 0.03 + 0.04 * rel
        else: emo["panic"] = 0.03 + 0.05 * rel
        emo["fear"] = 0.02
    if surprise > 0.4: emo["seeking"] = emo.get("seeking", 0) + 0.05
    if source == "qq" and ok: emo["care"] = emo.get("care", 0) + 0.03
    importance = min(1.0, 0.3 + 0.5 * rel + 0.3 * surprise + (0.1 if not ok else 0))
    return {"dims": dims, "emotions": emo, "importance": round(importance, 2), "why": str(what)[:40]}

def apply(ap):
    if not ap: return
    try:
        from aqi.social import affect
        for k, v in (ap.get("emotions") or {}).items():
            if v: affect.feel(k, v, ap.get("why", ""))
        affect.apply(0.03 if ap["dims"]["一致"] > 0 else -0.03, 0.02, ap.get("why", ""))
    except Exception:
        pass
    try:
        from aqi.core import runtime
        runtime.save("last_appraisal", ap)
    except Exception:
        pass
