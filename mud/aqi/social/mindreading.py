"""读心：从一句话推断他此刻的意图/态度/知道什么。
- 有模型时走语义层；没有时用保守回退（不假装读心）。
- 结果按人存，供 practices/人格注入使用。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "mindreading"
POS = ("谢谢", "喜欢", "厉害", "可爱", "真好", "辛苦了")
NEG = ("烦", "滚", "闭嘴", "无聊", "没用")
HELP = ("帮我", "怎么", "怎么办", "在哪", "能不能", "教我")
CARE = ("你还好", "没事吧", "早点睡", "注意", "担心")

def _fallback(text, addressed=False):
    t = str(text or "")
    senti = 0.0
    if any(w in t for w in POS): senti += 0.5
    if any(w in t for w in NEG): senti -= 0.4
    intent = "闲聊"
    if any(w in t for w in CARE): intent = "关心"
    elif any(w in t for w in HELP): intent = "求助"
    elif "？" in t or "?" in t: intent = "问"
    return {"addressed": addressed, "sentiment": senti, "intent": intent,
            "about": t[:40], "knows": [], "note": ""}

def read(text, who="", addressed=False, use_llm=True):
    t = str(text or "").strip()
    if not t: return {}
    out = None
    if use_llm and addressed:
        try:
            from aqi.mind import understand
            out = understand.parse("social", t, {}, {})
        except Exception:
            out = None
    if not out: out = _fallback(t, addressed)
    out["who"] = str(who); out["ts"] = time.time()
    d = runtime.load(KEY, {})
    d[str(who)] = out
    d = {k: v for k, v in d.items() if time.time() - float(v.get("ts", 0)) < 7 * 86400}
    runtime.save(KEY, d)
    return out

def model(who=""):
    return (runtime.load(KEY, {}) or {}).get(str(who)) or {}

def brief(who=""):
    m = model(who)
    if not m: return ""
    s = float(m.get("sentiment") or 0)
    att = "偏冷" if s < -0.2 else ("偏暖" if s > 0.2 else "中性")
    return f"他像是在{m.get('intent','闲聊')}，对你{att}"
