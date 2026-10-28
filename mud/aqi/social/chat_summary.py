"""按人小结：把和某人的近期聊天压成几句长期记得的事。
- 攒够若干条再压，避免每条都调模型
- 摘要同时写进统一记忆（world=qq, kind=person）
"""
import sys, time, threading
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "chat_summary"
BUF = "chat_buffer"

def get(uid):
    try:
        from aqi.social import people
        return people.summary(uid)
    except Exception:
        return ""

def _buffer(uid):
    return (runtime.load(BUF, {}) or {}).get(str(uid)) or []

def add(uid, name, text):
    uid = str(uid); text = str(text or "").strip()
    if not uid or not text: return
    d = runtime.load(BUF, {})
    e = d.setdefault(uid, {"name": name or "", "lines": []})
    e["lines"] = (e.get("lines") or [])[-20:] + [text[:120]]
    runtime.save(BUF, d)
    if len(e["lines"]) >= 10:
        threading.Thread(target=_update, args=(uid, name or e.get("name") or ""), daemon=True).start()

def _update(uid, name):
    d = runtime.load(BUF, {})
    e = d.get(uid) or {}
    lines = (e.get("lines") or [])[-20:]
    if len(lines) < 6: return
    # 先清空，避免并发重复总结
    d[uid] = {"name": name, "lines": []}
    runtime.save(BUF, d)
    summary = ""
    try:
        from aqi.core import llmcfg
        out = llmcfg.ask_system(
            "把这段聊天里关于这个人的事实压成 2 句：他是谁、聊过什么、在意什么。只写事实，不评论。",
            f"对方：{name}\n" + "\n".join(lines), temp=0.2, max_tokens=100, module="chat_summary", timeout=20)
        summary = (out or "").strip()[:180]
    except Exception:
        summary = ""
    if not summary:
        return
    try:
        from aqi.social import people
        people.set_summary(uid, summary)
    except Exception:
        pass
    try:
        from aqi.memory import memories
        memories.remember(f"关于{name}：{summary}", 0.55, kind="person", world="qq")
    except Exception:
        pass

def refresh_all():
    return {u: get(u) for u in (runtime.load(KEY, {}) or {})}
