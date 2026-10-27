"""游戏状态词表：只写有证据的映射，不猜。
证据来源：
  1) 数值档位——从 106 个 hp 样本统计出的区间（见下）
  2) 机制——xkx2001 源码 feature/damage.c heal_up：food<1 或 water<1 时不再回复精/气
未知项显式标 unknown，交给上游决定，不用模型脑补。
"""

# 观测到的档位（分母 300）：
#   食物   -1..29 [饥饿]   33..111 [缺食]
#   饮水    0..32 [饥渴]   33..52  [缺水]
BANDS = {
    "food":  [(0.10, "饥饿"), (0.40, "缺食"), (1.01, "正常")],
    "water": [(0.11, "饥渴"), (0.18, "缺水"), (1.01, "正常")],
}

UNKNOWN = "unknown"

def label(kind, value, maximum):
    if value is None or not maximum:
        return UNKNOWN
    r = value / maximum
    for bound, name in BANDS[kind]:
        if r < bound:
            return name
    return UNKNOWN

def snapshot(hp):
    """把 hp 数值翻译成状态词 + 建议动作。"""
    if not hp:
        return {"food": UNKNOWN, "water": UNKNOWN, "fatigue": UNKNOWN, "actions": []}
    f, mf = hp.get("food"), hp.get("max_food")
    w, mw = hp.get("water"), hp.get("max_water")
    out = {"food": label("food", f, mf), "water": label("water", w, mw)}
    # 源码确定的规则：食物或饮水 < 1 时，精与气不再恢复
    out["fatigue"] = "恢复受阻" if (f is not None and f < 1 or w is not None and w < 1) else UNKNOWN
    acts = []
    if out["water"] in ("饥渴", "缺水"):
        acts.append(("补水", 1.0 if out["water"] == "饥渴" else 0.8))
    if out["food"] in ("饥饿", "缺食"):
        acts.append(("进食", 0.95 if out["food"] == "饥饿" else 0.75))
    return {**out, "actions": acts}
