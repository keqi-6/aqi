"""P3a：把 QQ Surface 的一屏渲染成给 LLM 的文本块。

纯函数；不调用 LLM、不发消息、不读环境变量。
"""
from __future__ import annotations

from typing import Any, Optional


def screen_block(snapshot: Optional[dict], target: str = "",
                 channel: str = "群聊", limit: int = 12) -> str:
    lines = [f"【{channel}】", "【这一屏】"]
    msgs = list((snapshot or {}).get("messages") or [])[-max(1, int(limit)):]
    for m in msgs:
        text = str(getattr(m, "text", "") or "").replace("\n", " / ").strip()
        if not text:
            continue
        who = "我" if bool(getattr(m, "from_me", False)) else str(getattr(m, "who", "") or "?")
        lines.append(f"{who}: {text}")
    lines.append("【现在这条】" + str(target or "").strip())
    lines.append("想接就写 0-3 条短句；不想接就只输出 [SKIP]，不要解释。")
    return "\n".join(lines)
