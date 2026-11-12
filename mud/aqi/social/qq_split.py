"""P2a：QQ 分段纯函数（薄封装）。

只按换行把一段回复拆成独立消息：
- 群：最多 3 条；多出的并进最后一条，用“；”连接。
- 私聊：不压条数，只去空行。
- 不按标点/长度强行切；不做语义判断；不发送。

分段规则**只有一处实现**：`humanize.shape`。这里只负责把它切回 list，
避免两套阈值各调各的（原先是 3 段两份手写逻辑，改一处忘一处）。
"""
from __future__ import annotations

from typing import List

from aqi.social import humanize


def split(text: str, group: bool = True) -> List[str]:
    shaped = humanize.shape(text, 3 if group else 0)
    return [p for p in shaped.split("\n") if p.strip()]
