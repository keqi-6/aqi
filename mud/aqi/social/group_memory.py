"""群记忆块：每个群一份"最近聊到哪了"，跨会话保留。
夜間由反思流程刷新；平时只读，不阻塞回复。
"""
import time
from aqi.core import runtime

KEY = "group_memory"
TTL = 3 * 86400

def all_blocks():
    return runtime.load(KEY, {})

def get(group_id):
    b = all_blocks().get(str(group_id))
    if not b: return None
    if time.time() - b.get("ts", 0) > TTL: return None
    return b

def save_block(group_id, summary, n=0):
    d = all_blocks()
    d[str(group_id)] = {"summary": summary[:300], "n": n, "ts": time.time()}
    runtime.save(KEY, d)

def recent_lines(group_id="", hours=24, limit=40):
    if not str(group_id or "").strip():
        return []
    try:
        import bus
        _tech = ("插件", "系统", "程序", "接入", "世界书", "长期记忆", "记忆不保存", "bot", "模型", "代码")
        rows = [m for m in bus.recent(hours * 3600, "qq") if m.get("kind") in ("in", "out")
                and m.get("visibility") != "private" and str(m.get("group_id") or "") == str(group_id)
                and str(m.get("text") or "").strip()
                and not any(k in str(m.get("text") or "") for k in _tech)]
        return [f"{m.get('who') or '我'}: {str(m.get('text'))[:60]}" for m in rows[-limit:]]
    except Exception:
        return []

def refresh(group_id=""):
    """用一次便宜调用把最近一天压成几句话（夜间跑）。"""
    if not str(group_id or "").strip():
        return None
    old = get(group_id)
    if old and time.time() - old.get("ts", 0) < 6 * 3600:
        return old.get("summary")
    lines = recent_lines(group_id)
    if len(lines) < 3: return None
    try:
        from aqi.core import llmcfg
        text = "\n".join(lines)
        out = llmcfg.ask_system(
            "把这段群聊压成 2-3 句中文：群里最近在聊什么、阿栖参与了什么。只写事实，不要评论。",
            text, temp=0.2, max_tokens=120, module="group_memory", side="chat")
        if out and out.strip():
            save_block(group_id, out.strip(), len(lines))
            return out.strip()
    except Exception:
        pass
    return None
