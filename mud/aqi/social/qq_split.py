"""P2a：QQ 分段纯函数。

只按换行把一段回复拆成独立消息：
- 群：最多 3 条；多出的并进最后一条，用“；”连接。
- 私聊：不压条数，只去空行。
- 不按标点/长度强行切；不做语义判断；不发送。

真正的“单一分段 owner”在 P2b 接 output/delivery 时使用。
"""
from __future__ import annotations

import re
from typing import List


def split(text: str, group: bool = True) -> List[str]:
    t = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    parts = [p.strip() for p in re.split(r"\n+", t) if p.strip()]
    if not parts:
        return []
    if group and len(parts) > 3:
        parts = parts[:2] + ["；".join(parts[2:])]
    return parts
