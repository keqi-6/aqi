"""P2c：QQ 分段投递的纯 outbox。

只负责按顺序把非空段交给调用方提供的 send；不构造 AstrBot 消息、
不写 bus、不判断频道。host 负责把 send 接到 context.send_message。
"""
from __future__ import annotations

from typing import Awaitable, Callable, Iterable, List

Send = Callable[[str], Awaitable[None]]


async def deliver(segments: Iterable[str], send: Send) -> List[str]:
    sent: List[str] = []
    for raw in segments or []:
        text = str(raw or "").strip()
        if not text:
            continue
        await send(text)
        sent.append(text)
    return sent
