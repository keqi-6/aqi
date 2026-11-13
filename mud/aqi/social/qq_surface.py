"""QQ Surface 时间线（P1a）：纯状态，不发消息、不调 LLM、不碰 host。

只做一件事：把显式带 conversation_key / visibility 的 QQ 记录，按会话
维护成一条有顺序、有未读、有 cursor 的时间线。群和私聊严格隔离，不从
文本猜频道，不给缺失标签的记录补默认值。

设计边界：
- 群 key: qq:group:<id>，visibility=public
- 私 key: qq:private:<peer>，visibility=private
- 缺 key / 缺 visibility / 前缀与 visibility 不一致的记录直接拒绝。
- 未读只算入站（in/image），自己发出的不计。
"""
from __future__ import annotations

import bisect
import math
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional


_GROUP = "qq:group:"
_PRIVATE = "qq:private:"
_KINDS = {"in", "out", "image"}


@dataclass(frozen=True)
class SurfaceMessage:
    id: str
    ts: float
    kind: str
    who: str
    text: str
    conversation_key: str
    visibility: str
    addressed: bool = False
    reply_to: str = ""
    image: bool = False
    from_me: bool = False


def _channel_visibility(key: str) -> Optional[str]:
    if key.startswith(_GROUP) and len(key) > len(_GROUP):
        return "public"
    if key.startswith(_PRIVATE) and len(key) > len(_PRIVATE):
        return "private"
    return None


def _normalize(record: Dict[str, Any]) -> Optional[SurfaceMessage]:
    if not isinstance(record, dict):
        return None
    if record.get("source") not in (None, "qq"):
        return None
    try:
        mid = str(record.get("id") or "").strip()
        key = str(record.get("conversation_key") or "").strip()
        vis = str(record.get("visibility") or "").strip()
        kind = str(record.get("kind") or "").strip()
        ts = float(record.get("ts"))
    except (TypeError, ValueError):
        return None
    if not mid or not key or not vis or kind not in _KINDS:
        return None
    if not math.isfinite(ts):
        return None
    expected = _channel_visibility(key)
    if expected is None or vis not in ("public", "private") or vis != expected:
        return None
    who = str(record.get("who") or "")
    text = str(record.get("text") or "")
    from_me = record.get("from_me")
    if from_me is None:
        from_me = kind == "out"
    return SurfaceMessage(
        id=mid,
        ts=ts,
        kind=kind,
        who=who,
        text=text,
        conversation_key=key,
        visibility=vis,
        addressed=bool(record.get("addressed")),
        reply_to=str(record.get("reply_to") or ""),
        image=bool(record.get("image")) or kind == "image",
        from_me=bool(from_me),
    )


class ConversationTimeline:
    """单个会话的时间线；不跨会话，不持久化。"""

    def __init__(self, key: str, visibility: str, capacity: int = 200):
        if _channel_visibility(key) != visibility:
            raise ValueError("conversation key / visibility mismatch")
        self.key = key
        self.visibility = visibility
        self.capacity = max(1, int(capacity))
        self.messages: List[SurfaceMessage] = []
        self._ids: set[str] = set()
        self.last_read_id = ""
        self.last_read_ts: Optional[float] = None
        self.trimmed = 0

    def append(self, msg: SurfaceMessage) -> bool:
        if msg.conversation_key != self.key or msg.visibility != self.visibility:
            return False
        if msg.id in self._ids:
            return False
        # 按 ts 插入；同一 ts 保持到达顺序（bisect_right）。
        pos = bisect.bisect_right([m.ts for m in self.messages], msg.ts)
        self.messages.insert(pos, msg)
        self._ids.add(msg.id)
        if len(self.messages) > self.capacity:
            drop = len(self.messages) - self.capacity
            for old in self.messages[:drop]:
                self._ids.discard(old.id)
            self.messages = self.messages[drop:]
            self.trimmed += drop
        return True

    def mark_read(self, message_id: str = "") -> bool:
        if not self.messages:
            return False
        target = None
        if message_id:
            target = next((m for m in self.messages if m.id == message_id), None)
            if target is None:
                return False
        else:
            target = self.messages[-1]
        self.last_read_id = target.id
        self.last_read_ts = target.ts
        return True

    @property
    def unread(self) -> int:
        n = 0
        for m in self.messages:
            if m.from_me or m.kind == "out":
                continue
            if self.last_read_ts is None or m.ts > self.last_read_ts:
                n += 1
        return n

    def screen(self, n: int = 20) -> List[SurfaceMessage]:
        if n <= 0:
            return []
        return list(self.messages[-int(n):])

    def scroll(self, before_id: str = "", n: int = 20) -> List[SurfaceMessage]:
        if not self.messages or n <= 0:
            return []
        if not before_id:
            return self.screen(n)
        idx = next((i for i, m in enumerate(self.messages) if m.id == before_id), None)
        if idx is None:
            return []
        return list(self.messages[max(0, idx - int(n)):idx])

    def snapshot(self, n: int = 20) -> Dict[str, Any]:
        return {
            "key": self.key,
            "visibility": self.visibility,
            "messages": self.screen(n),
            "unread": self.unread,
            "last_read_id": self.last_read_id,
            # 游标要一起给出去：渲染层靠它判断哪些是"还没看过的"。
            # 只给 id 的话渲染层无法比较先后（id 不保证有序）。
            "last_read_ts": self.last_read_ts,
            "total": len(self.messages),
            "trimmed": self.trimmed,
        }


class QqSurface:
    """QQ Surface 的纯时间线集合；host 集成在后续阶段，不在这里发送。"""

    def __init__(self, capacity: int = 200):
        self.capacity = max(1, int(capacity))
        self.timelines: Dict[str, ConversationTimeline] = {}

    def observe(self, record: Dict[str, Any]) -> bool:
        msg = _normalize(record)
        if msg is None:
            return False
        tl = self.timelines.get(msg.conversation_key)
        if tl is None:
            tl = ConversationTimeline(msg.conversation_key, msg.visibility,
                                      capacity=self.capacity)
            self.timelines[msg.conversation_key] = tl
        return tl.append(msg)

    def observe_many(self, records: Iterable[Dict[str, Any]]) -> int:
        return sum(1 for r in records if self.observe(r))

    def snapshot(self, key: str, n: int = 20) -> Optional[Dict[str, Any]]:
        tl = self.timelines.get(key)
        return tl.snapshot(n) if tl else None

    def mark_read(self, key: str, message_id: str = "") -> bool:
        tl = self.timelines.get(key)
        return tl.mark_read(message_id) if tl else False

    def scroll(self, key: str, before_id: str = "", n: int = 20) -> List[SurfaceMessage]:
        tl = self.timelines.get(key)
        return tl.scroll(before_id, n) if tl else []

    def keys(self) -> List[str]:
        return sorted(self.timelines)
