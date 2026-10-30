"""按会话小结：只压缩同一个 conversation_key 的聊天。

- 群聊/私聊/不同群不共享 buffer 或摘要；
- 摘要只写 chat_summary 的 scope 桶，不直接写全局 people；
- 旧调用无 key 时归入 legacy:<uid>，不冒充具体群/私聊。
"""
import sys, time, threading
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

STORE = "chat_summary"
BUF = "chat_buffer"


def _scope(uid, key=""):
    return str(key or ("legacy:" + str(uid)))


def get(uid, key=""):
    e = (runtime.load(STORE, {}) or {}).get(_scope(uid, key)) or {}
    return str(e.get("summary") or "")


def _buffer(scope):
    return (runtime.load(BUF, {}) or {}).get(str(scope)) or {}


def add(uid, name, text, key=""):
    uid = str(uid); text = str(text or "").strip(); scope = _scope(uid, key)
    if not uid or not text: return
    d = runtime.load(BUF, {})
    e = d.setdefault(scope, {"uid": uid, "key": scope, "name": name or "", "lines": []})
    e["lines"] = (e.get("lines") or [])[-20:] + [text[:120]]
    runtime.save(BUF, d)
    if len(e["lines"]) >= 10:
        threading.Thread(target=_update, args=(scope, uid, name or e.get("name") or ""), daemon=True).start()


def _update(scope, uid, name):
    d = runtime.load(BUF, {})
    e = d.get(scope) or {}
    lines = (e.get("lines") or [])[-20:]
    if len(lines) < 6: return
    # 先清空，避免并发重复总结
    d[scope] = {"uid": uid, "key": scope, "name": name, "lines": []}
    runtime.save(BUF, d)
    summary = ""
    try:
        from aqi.core import llmcfg
        out = llmcfg.ask_system(
            "把这段聊天里关于这个人的事实压成 2 句：他是谁、聊过什么、在意什么。只写事实，不评论。",
            f"对方：{name}\n" + "\n".join(lines), temp=0.2, max_tokens=100, module="chat_summary", timeout=20, side="chat")
        summary = (out or "").strip()[:180]
    except Exception:
        summary = ""
    if not summary:
        return
    st = runtime.load(STORE, {}) or {}
    st[scope] = {"uid": uid, "key": scope, "name": name, "summary": summary,
                 "updated": time.time()}
    runtime.save(STORE, st)
    try:
        from aqi.social import people
        vis = "private" if str(scope).startswith("qq:private:") else "public"
        people.add_fact(uid, summary, key=scope, visibility=vis,
                        source="chat_summary", refs=[scope])
    except Exception:
        pass


def refresh_all():
    return {s: str(e.get("summary") or "")
            for s, e in (runtime.load(STORE, {}) or {}).items()}
