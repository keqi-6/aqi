from aqi.social import affect
from aqi.core.num import num
def _d(pre, post, k):
    try: return (post.get(k) or 0) - (pre.get(k) or 0)
    except Exception: return 0

def on_action(ctx, action, result, state, room="", ok=True):
    """情绪跟着"需求有没有被满足"走，不跟着动作次数走。"""
    a = action if isinstance(action, dict) else {}
    pre = a.get("pre") or {}
    post = a.get("post") or (state or {}).get("hp_num") or {}
    df, dw = _d(pre, post, "food"), _d(pre, post, "water")
    reason = ""
    if df >= 5:   affect.apply(0.08, 0.03, "吃饱了些"); reason = "food"
    if dw >= 5:   affect.apply(0.08, 0.03, "解了渴"); reason = "water"

    if not ok:    affect.apply(-0.03, 0.0, "没做成")
    if num(post, "food") < 10 or num(post, "water") < 10:
        affect.apply(-0.04, 0.02, "又渴又饿")
    return affect.current()
