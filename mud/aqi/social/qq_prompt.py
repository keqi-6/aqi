"""P3a：把 QQ Surface 的一屏渲染成给 LLM 的文本块。

纯函数；不调用 LLM、不发消息、不读环境变量。

一屏要像她真的在看手机：
- 每条带时间（"刚刚""3分钟前"），群里的话有先后，人靠这个判断接不接得上；
- 标题写清这是哪个群 / 和谁的私聊，多个会话混进上下文时不会串；
- 不写"新的/未读"——那是系统游标的说法，她没有游标。
"""
from __future__ import annotations

import time
from typing import Optional


def _age_text(ts, now=None):
    """距现在多久，用人话。与 aqi.social.qq_mind._age 同一套措辞。"""
    try:
        t = float(ts)
    except (TypeError, ValueError):
        return ""
    if t <= 0:
        return ""
    d = max(0.0, (now if now is not None else time.time()) - t)
    if d < 60:
        return "刚刚"
    if d < 3600:
        return f"{int(d // 60)}分钟前"
    if d < 86400:
        return f"{int(d // 3600)}小时前"
    return f"{int(d // 86400)}天前"


def _scope_title(key):
    """这个会话叫什么。群用群名，私聊用对方名字；查不到就退回 id。"""
    key = str(key or "")
    title = ""
    try:
        from aqi.social import qq_scopes
        title = str((qq_scopes.get(key) or {}).get("title") or "").strip()
    except Exception:
        title = ""
    if title:
        return title
    if key.startswith("qq:group:"):
        return "群 " + key.split(":", 2)[2]
    if key.startswith("qq:private:"):
        return "私聊 " + key.split(":", 2)[2]
    return key or "未知会话"


def screen_block(snapshot: Optional[dict], target: str = "",
                 channel: str = "", limit: int = 12) -> str:
    """纯函数：只渲染，不动已读游标。

    已读由调用方在 prompt 真的注入之后推进（见 aqi.social.qq_surface.mark_read）。
    如果在这里推进，本轮一旦失败（模型报错/请求被丢），这一屏就再也不会被看到。
    """
    snap = snapshot or {}
    key = str(snap.get("key") or "")
    where = _scope_title(key)
    kind = "私聊" if str(snap.get("visibility") or "") == "private" else "群聊"
    lines = [f"【{kind}：{where}】", "【这一屏】"]
    msgs = list(snap.get("messages") or [])[-max(1, int(limit)):]
    now = time.time()
    for m in msgs:
        text = str(getattr(m, "text", "") or "").replace("\n", " / ").strip()
        if not text:
            continue
        who = "我" if bool(getattr(m, "from_me", False)) else str(getattr(m, "who", "") or "?")
        when = _age_text(getattr(m, "ts", 0), now)
        lines.append(f"[{when}] {who}: {text}" if when else f"{who}: {text}")
    lines.append("【现在这条】" + str(target or "").strip())
    lines.append("想接就写 0-3 条短句；不想接就只输出 [SKIP]，不要解释。")
    return "\n".join(lines)
