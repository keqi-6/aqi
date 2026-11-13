"""P1b：QQ Surface shadow 接入。

只把真实的入站/出站记录喂给 QqSurface，并可选写一份本地 shadow 日志。
不发送、不改 prompt、不改 output/route/delivery。

开关：AQI_SURFACE_SHADOW=1/true/yes/on
日志：AQI_SURFACE_LOG（默认 /tmp/aqi_surface_shadow.jsonl；设为空串关闭）
"""
from __future__ import annotations

import json
import os
import threading
import time
from typing import Any, Dict, Optional

from aqi.social import qq_surface

_SURFACE: Optional[qq_surface.QqSurface] = None
_LOCK = threading.Lock()
_STATS = {"accepted": 0, "rejected": 0, "written": 0}


def enabled() -> bool:
    return str(os.environ.get("AQI_SURFACE_SHADOW", "0")).strip().lower() in (
        "1", "true", "yes", "on")


def reset() -> None:
    global _SURFACE
    with _LOCK:
        _SURFACE = None
        _STATS.update({"accepted": 0, "rejected": 0, "written": 0})


def _surface() -> qq_surface.QqSurface:
    global _SURFACE
    if _SURFACE is None:
        _SURFACE = qq_surface.QqSurface(capacity=200)
    return _SURFACE


def _log_path() -> str:
    return str(os.environ.get("AQI_SURFACE_LOG", "/tmp/aqi_surface_shadow.jsonl"))


def _append(record: Dict[str, Any]) -> None:
    path = _log_path().strip()
    if not path:
        return
    try:
        row = {
            "ts": time.time(),
            "id": record.get("id"),
            "conversation_key": record.get("conversation_key"),
            "visibility": record.get("visibility"),
            "kind": record.get("kind"),
            "who": record.get("who"),
            "text": str(record.get("text") or "")[:500],
            "addressed": bool(record.get("addressed")),
        }
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        _STATS["written"] += 1
    except Exception:
        pass


def observe_record(record: Any) -> bool:
    """喂一条 bus 记录；未开启或标签不全时安全返回 False。"""
    if not enabled() or not isinstance(record, dict):
        return False
    try:
        with _LOCK:
            ok = _surface().observe(record)
            _STATS["accepted" if ok else "rejected"] += 1
        if ok:
            _append(record)
        return ok
    except Exception:
        with _LOCK:
            _STATS["rejected"] += 1
        return False


def snapshot(key: str, n: int = 20) -> Optional[Dict[str, Any]]:
    with _LOCK:
        return _surface().snapshot(key, n) if _SURFACE else None


def mark_read(key: str, message_id: str = "") -> bool:
    """把某个会话的已读游标推到最后一条（或指定那条）。

    只该在 prompt 真的注入之后调用：提前推进等于把没读过的话标记成读过，
    下一轮 she 就再也看不到它们了。
    """
    if not enabled() or _SURFACE is None:
        return False
    with _LOCK:
        return _SURFACE.mark_read(key, message_id)


def stats() -> Dict[str, int]:
    with _LOCK:
        return dict(_STATS)
