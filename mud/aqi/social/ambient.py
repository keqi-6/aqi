"""稳定背景窗口：攒够 4 条新消息整批换，不每轮重排（Estrella 的做法）。"""
import sys
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

def pick(group, window=10, batch=4):
    d = runtime.load("qq_ambient", {})
    g = d.setdefault(str(group), {"ids": [], "seen": 0, "batch": []})
    try:
        import bus
        rows = [m for m in bus.recent(7200, "qq") if m.get("kind") in ("in", "out")
                and m.get("visibility") != "private" and str(m.get("text") or "").strip()]
    except Exception:
        rows = []
    if not rows: return []
    texts = [f"{m.get('who') or '我'}: {str(m.get('text'))[:60]}" for m in rows[-window:]]
    # 只有新消息够一批才更新，否则保持上一批（粘性）
    if len(texts) and (not g.get("batch") or len(rows) - g.get("seen", 0) >= batch):
        g["batch"] = texts[-window:]
        g["seen"] = len(rows)
        d[str(group)] = g; runtime.save("qq_ambient", d)
    return g.get("batch") or texts[-window:]
