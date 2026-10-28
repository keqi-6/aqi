"""在游戏里学命令：help <topic> → 语义理解 → 存成知识。
不假设命令存在，不假设效果；学过的才用。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "cmd_help"
TOPICS = ["learn", "practice", "dazuo", "skills", "score", "kill", "fight", "sell", "buy", "sleep"]

def load(): return runtime.load(KEY, {})
def save(d): runtime.save(KEY, d)

def next_topic():
    d = load()
    for t in TOPICS:
        if not d.get(t): return t
    return ""

def record(topic, raw):
    topic = str(topic or "").lower()
    out = None
    try:
        from aqi.mind import understand
        out = understand.parse("help", raw, {}, {})
    except Exception:
        out = None
    d = load(); d[topic] = {"ts": time.time(), "raw": str(raw)[:400], "info": out or {}}
    save(d)
    try:
        from aqi.memory import knowledge
        if out and out.get("what"):
            knowledge.add("命令：" + (out.get("command") or topic), out["what"] + " " + out.get("syntax", ""), "help")
    except Exception:
        pass
    return out

def known(topic):
    return bool((load().get(str(topic)) or {}).get("info"))

def syntax(topic):
    return ((load().get(str(topic)) or {}).get("info") or {}).get("syntax") or ""


def restorative():
    """help 里明确说恢复/内力/气血的，才考虑用。"""
    for t in ("dazuo",):
        if not known(t): continue
        info = (load().get(t) or {}).get("info") or {}
        txt = str(info.get("what") or "") + str(info.get("effect") or "")
        if any(k in txt for k in ("恢复", "内力", "气血", "疗伤")):
            return t
    return ""
