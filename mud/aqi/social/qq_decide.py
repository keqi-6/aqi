"""P3b：她把“不想接”表达成完整标记时，做精确识别。

只认完整标记，不做子串匹配；正文里提到 [SKIP] 不会被误判。
"""
from __future__ import annotations


def should_skip(text: str) -> bool:
    t = str(text or "").strip().lower()
    return t in ("[skip]", "【skip】", "skip")
