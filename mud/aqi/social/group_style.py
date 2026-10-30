"""群友说话风格：从真实消息里学节奏、口头禅、样例，跨会话保留。
参考 MaiBot 的表达学习 / qq-bridge 的群语感，但不额外调模型（夜间才提炼一次）。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import re, sys, time
sys.path.insert(0, MUD + "")
from collections import Counter, defaultdict
from aqi.core import runtime

KEY = "group_style"
STOP = set("的了是在我你他她它们这那有和与就不都也还很更最一个些什么怎么可以没有就是不过然后因为所以但是")

def _rows(days=7):
    out = []
    try:
        import bus as _bus_mod
        for line in open(_bus_mod.BUS, encoding="utf-8"):
            try: r = __import__("json").loads(line)
            except Exception: continue
            if r.get("source") != "qq" or r.get("kind") != "in": continue
            if r.get("visibility") == "private": continue
            if time.time() - r.get("ts", 0) > days * 86400: continue
            t = str(r.get("text") or "").strip()
            if 1 <= len(t) <= 120: out.append((r.get("who") or "?", t, r.get("ts", 0)))
    except Exception:
        pass
    return out

def _phrases(texts, top=6):
    cnt = Counter()
    for t in texts:
        for m in re.findall(r"[\u4e00-\u9fa5]{2,4}", t):
            if any(ch in STOP for ch in m): continue
            cnt[m] += 1
    return [w for w, c in cnt.most_common(top * 3) if c >= 3][:top]

def ingest(days=7):
    rows = _rows(days)
    if len(rows) < 5: return None
    by = defaultdict(list)
    for who, t, ts in rows: by[who].append((t, ts))
    people = {}
    for who, items in by.items():
        texts = [t for t, _ in items]
        L = [len(t) for t in texts]
        people[str(who)] = {
            "n": len(texts),
            "avg": round(sum(L) / len(L), 1),
            "short": round(sum(1 for x in L if x <= 10) / len(L), 2),
            "end_punct": round(sum(1 for t in texts if t and t[-1] in "。！？!?…") / len(L), 2),
            "examples": [t for t in texts[-6:] if 4 <= len(t) <= 30][-2:],
        }
    L = [len(t) for _, t, _ in rows]
    ts = sorted(x[2] for x in rows)
    stats = {
        "n": len(rows),
        "avg": round(sum(L) / len(L), 1),
        "short_ratio": round(sum(1 for x in L if x <= 12) / len(L), 2),
        "q_ratio": round(sum(1 for _, t, _ in rows if "？" in t or "?" in t) / len(rows), 2),
        "burst": round(sum(1 for a, b in zip(ts, ts[1:]) if b - a < 10) / max(1, len(ts) - 1), 2),
        "phrases": _phrases([t for _, t, _ in rows]),
        "exemplars": [t for _, t, _ in rows[-12:] if 5 <= len(t) <= 26][-3:],
        "people": people,
        "ts": time.time(),
    }
    runtime.save(KEY, stats)
    return stats

def load():
    return runtime.load(KEY, {})

def block():
    s = load()
    if not s: return ""
    p = "、".join(s.get("phrases") or [])
    ex = "；".join(f"「{x}」" for x in (s.get("exemplars") or [])[:2])
    return (f"群里平均 {s['avg']:.0f} 字，{s['short_ratio']:.0%} 是短句，"
            f"{s['q_ratio']:.0%} 带问号，{s['burst']:.0%} 连发"
            + (f"；常说的词：{p}" if p else "")
            + (f"；像这样：{ex}" if ex else ""))

def refresh_phrases():
    """夜间：用一次便宜调用提炼 3-5 个口头禅（失败就沿用 n-gram）。"""
    rows = _rows(3)
    if len(rows) < 20: return None
    s = load() or {}
    try:
        from aqi.core import llmcfg
        text = "\n".join(f"{t}" for _, t, _ in rows[-150:])
        out = llmcfg.ask_system(
            "从这段群聊里挑 3-5 个群友常用的口头禅/语气词，只输出词，用顿号隔开，不要解释。",
            text, temp=0.2, max_tokens=60, module="group_style", side="chat")
        if out:
            words = [w.strip() for w in re.split(r"[、,，\s]+", out) if 1 <= len(w.strip()) <= 6][:5]
            if words:
                s["phrases"] = words
                s["phrases_ts"] = time.time()
                runtime.save(KEY, s)
                return words
    except Exception:
        pass
    return None

if __name__ == "__main__":
    st = ingest()
    print(block())
    print("人数:", len((st or {}).get("people") or {}))
