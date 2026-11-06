"""群聊心智：持续读群，而不是只在被叫到时看一眼前 6 条。
- 话题线索（最近在聊什么）
- 悬着的问题（谁问了、还没答）
- 谁在说话
- 她上次说了什么
- 气氛（简单情绪词）
"""
import sys, re, time
from aqi.core import runtime
from aqi.core.paths import INSTANCE

KEY = "qq_mind"
QWORDS = ("？", "?", "吗", "呢", "怎么", "为什么", "哪", "谁", "多少", "多久", "能不能", "是不是")

def _load():
    return runtime.load(KEY, {})

def _save(d):
    runtime.save(KEY, d)


def scope(group_id="", private=False, who=""):
    """QQ 事件的唯一桶键：群用 group_id，私聊用 private:<who>。

    不再用空串表示私聊，也不允许默认群号。
    """
    if private:
        return "private:" + str(who or "unknown")
    return str(group_id or "")


def latest_group(seconds=86400):
    """最近一个公开群号；只从 bus 的显式 group_id/visibility 取，不猜。"""
    if INSTANCE:
        return ""
    try:
        import bus
        for m in reversed(bus.recent(seconds, "qq")):
            if m.get("visibility") != "private" and m.get("group_id"):
                return str(m["group_id"])
    except Exception:
        pass
    return ""

def _topic(text):
    t = re.sub(r"\[[^\]]+\]|@\S+|\(.*?\)|（.*?）", "", str(text or ""))
    words = re.findall(r"[\u4e00-\u9fa5A-Za-z]{2,8}", t)
    stop = set("这个 那个 什么 怎么 就是 不是 我们 你们 他们 现在 还是 可以 一下 真的 有点 感觉".split())
    out = []
    for w in words:
        if w in stop or len(w) < 2: continue
        if w not in out: out.append(w)
    return " ".join(out[:4])

def ingest(group_id, who, text, ts=None):
    text = str(text or "").strip()
    if not text: return
    ts = ts or time.time()
    d = _load(); g = d.setdefault(str(group_id), {"topics": [], "questions": [], "people": {}, "mood": "", "her": []})
    # 谁在说话
    p = g["people"].setdefault(str(who), {"n": 0, "last": 0, "last_text": ""})
    p["n"] += 1; p["last"] = ts; p["last_text"] = text[:40]
    # 话题
    top = _topic(text)
    if top:
        if g["topics"] and ts - g["topics"][-1].get("ts", 0) < 600:
            g["topics"][-1]["text"] = (g["topics"][-1]["text"] + "；" + top)[-80:]
            g["topics"][-1]["ts"] = ts
        else:
            g["topics"].append({"text": top, "ts": ts})
        g["topics"] = g["topics"][-5:]
    # 悬着的问题
    if any(w in text for w in QWORDS):
        g["questions"].append({"who": str(who), "text": text[:60], "ts": ts, "answered": False})
        g["questions"] = g["questions"][-6:]
    # 气氛：近期累计小分，不因一条消息把整个群翻转成“轻松/低落”
    sc = int(g.get("mood_score", 0))
    if any(w in text for w in ("哈哈", "笑", "乐")):
        sc += 1
    if any(w in text for w in ("烦", "累", "难", "唉")):
        sc -= 1
    g["mood_score"] = max(-10, min(10, sc))
    if sc >= 2:
        g["mood"] = "轻松"
    elif sc <= -2:
        g["mood"] = "低落"
    else:
        g["mood"] = ""
    _save(d)

def her_said(group_id, text, ts=None):
    d = _load(); g = d.setdefault(str(group_id), {"topics": [], "questions": [], "people": {}, "mood": "", "her": []})
    now = ts or time.time()
    g.setdefault("her", []).append({"text": str(text)[:60], "ts": now})
    g["her"] = g["her"][-5:]
    # 她实际开口后，最近一条未答问题算作已回应；只关一条，更早的仍等过期。
    qs = [q for q in (g.get("questions") or [])
          if not q.get("answered") and float(q.get("ts") or 0) <= float(now)]
    if qs:
        max(qs, key=lambda q: float(q.get("ts") or 0))["answered"] = True
    _save(d)

def expire(group_id, mins=30):
    d = _load(); g = d.get(str(group_id))
    if not g: return None
    now = time.time()
    g["questions"] = [q for q in g.get("questions", []) if not q.get("answered") and now - q.get("ts", 0) < mins * 60]
    g["topics"] = [t for t in g.get("topics", []) if now - t.get("ts", 0) < 3600]
    _save(d); return g

def _age(ts):
    try:
        h = max(0.0, (time.time() - float(ts or 0)) / 3600)
        return "刚刚" if h < 1 else (f"{int(h)}小时前" if h < 24 else f"{int(h/24)}天前")
    except Exception:
        return ""

def summary(group_id):
    if not str(group_id or "").strip():
        return ""
    d = _load(); g = expire(group_id) or {}
    if not g: return ""
    parts = []
    if g.get("topics"):
        parts.append("在聊：" + g["topics"][-1]["text"][:60] + "（" + _age(g["topics"][-1].get("ts")) + "）")
        if len(g["topics"]) >= 2: parts.append("前一段：" + g["topics"][-2]["text"][:40])
    qs = [q for q in g.get("questions", []) if not q.get("answered")]
    if qs:
        q = qs[-1]; parts.append(f"还悬着：{q['who']} 问「{q['text'][:30]}」（{_age(q.get('ts'))}）")
    ppl = sorted(g.get("people", {}).items(), key=lambda kv: -kv[1].get("last", 0))
    if ppl: parts.append("最近说话：" + "、".join(k for k, _ in ppl[:3]))
    if g.get("mood"): parts.append("气氛：" + g["mood"])
    # 她的旧话不进"此刻"摘要，免得把当时的状态当成现在
    return "；".join(parts)

if __name__ == "__main__":
    ingest("g", "u", "你们今晚吃什么？")
    print(summary("g"))
