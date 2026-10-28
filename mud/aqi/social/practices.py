"""社交做法（借 Prom Week / Versu 的 social practices）：
先由规则+效用决定"这一轮做什么"，语言模型只负责把它说出口。
不做的事：不生成台词、不判断话题真假。
"""
import sys
sys.path.insert(0, "/opt/qqbot/mud")

MOVES = {
    "回答": "先答他最后问的那件事，答完就停",
    "接话": "接住他最后一句的情绪或事实，别换话题",
    "安慰": "先接住难受，不急着讲道理",
    "打趣": "轻轻损一句或自嘲，别用力过猛",
    "问一句": "顺着话题问一个具体的，不要连问",
    "说说自己": "说一点自己此刻的实况，别编",
    "安静": "这轮不用接",
}

import time
from aqi.core import runtime

def _stats():
    return runtime.load("practice_stats", {})

def note_pending(move, group=""):
    runtime.save("practice_pending", {"move": move, "group": str(group), "ts": time.time()})

def observe(text, group="", addressed=False):
    """被叫到/提到她，才算这次做法落地；单纯群友聊天不算。"""
    p = runtime.load("practice_pending", {})
    if not p or time.time() - p.get("ts", 0) > 300: return
    text = str(text or "")
    if not text.strip(): return
    if not (addressed or any(k in text for k in ("你", "阿栖", "小栖"))): return
    d = _stats(); m = p.get("move", "")
    e = d.setdefault(m, {"ok": 0, "no": 0})
    e["ok"] = int(e.get("ok", 0)) + 1
    runtime.save("practice_stats", d)
    runtime.save("practice_pending", {})

def expire(group=""):
    """5 分钟没人接 → 记一次没落地。"""
    p = runtime.load("practice_pending", {})
    if not p or time.time() - p.get("ts", 0) <= 300: return
    d = _stats(); m = p.get("move", "")
    e = d.setdefault(m, {"ok": 0, "no": 0})
    e["no"] = int(e.get("no", 0)) + 1
    runtime.save("practice_stats", d)
    runtime.save("practice_pending", {})

def choose(message="", addressed=False, mood="", valence=0.0, has_question=False, group_mood="", other=None):
    m = str(message or "")
    other = other or {}
    if addressed and other.get("intent") == "求助":
        return {"move": "回答", "why": "他在求助，先给能用的"}
    if addressed and float(other.get("sentiment") or 0) < -0.2:
        return {"move": "接话", "why": "他态度偏冷，先顺着，不硬开玩笑"}
    if not m and not addressed:
        return {"move": "安静", "why": "没有需要接的话"}
    if addressed and has_question:
        return {"move": "回答", "why": "他在问你，先答"}
    if addressed:
        return {"move": "接话", "why": "他在跟你说话"}
    st = _stats()
    if valence < -0.3 or mood in ("低落", "难受", "烦"):
        m = "安慰"
        if st.get(m, {}).get("no", 0) > st.get(m, {}).get("ok", 0) + 1:
            m = "接话"
        return {"move": m, "why": "气氛低" if m == "安慰" else "安慰没接住过，先顺着说"}
    if group_mood == "轻松":
        st = _stats()
        if st.get("打趣", {}).get("no", 0) > st.get("打趣", {}).get("ok", 0) + 1:
            return {"move": "接话", "why": "打趣没接住过，先顺着说"}
        return {"move": "打趣", "why": "气氛松，可以损一句"}
    if has_question:
        return {"move": "问一句", "why": "话题还开着，问具体的"}
    return {"move": "说说自己", "why": "没人点名，说点自己的实况"}
