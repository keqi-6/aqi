"""叙事身份：把经历编成"我是谁"，不是流水账。
- 章节：这一段在做什么
- 价值：从长期行为/反思里长出来的优先项
- 自我故事：最近几章连起来的一句话
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "narrative"

def load():
    return runtime.load(KEY, {"chapters": [], "values": [], "self_story": "", "ts": 0})

def save(d):
    d["ts"] = time.time(); runtime.save(KEY, d)

def _values(chapter, traits, insights):
    text = " ".join([str(chapter or "")] + list(traits or []) + [str(i.get("thought", "")) for i in (insights or [])])
    out = []
    for k, words in {
        "好奇": ("好奇", "看看", "探", "新地方"),
        "谨慎": ("谨慎", "先看", "稳", "别急"),
        "义气": ("义气", "帮", "答应", "朋友"),
        "自立": ("自己", "讨生活", "不靠"),
        "从容": ("不急", "慢慢", "从容"),
    }.items():
        if any(w in text for w in words): out.append(k)
    return out[:4]

def update(chapter="", traits=None, insights=None, values=None):
    """values 由 LLM 给（reflect3）；没给时才退回词表兜底。"""
    d = load(); ch = str(chapter or "").strip()[:30]
    if ch and (not d["chapters"] or d["chapters"][-1].get("title") != ch):
        d["chapters"].append({"title": ch, "ts": time.time()})
        d["chapters"] = d["chapters"][-12:]
    if values is not None:
        vals = [str(v).strip() for v in (values or []) if str(v).strip()][:4]
    else:
        vals = _values(ch, traits or [], insights or [])
    if vals: d["values"] = list(dict.fromkeys((d.get("values") or []) + vals))[-5:]
    chs = [c["title"] for c in d["chapters"][-3:] if c.get("title")]
    if chs: d["self_story"] = " → ".join(chs)
    save(d); return d

def brief():
    d = load()
    if not d.get("chapters") and not d.get("values"): return ""
    parts = []
    if d.get("self_story"): parts.append("过去这一路（旧）：" + d["self_story"])
    if d.get("values"): parts.append("你看重：" + "、".join(d["values"]))
    return "；".join(parts)

def value_weight(cons, world=None):
    v = set(load().get("values") or [])
    if not cons or not v: return cons
    if "好奇" in v: cons["好奇"] = cons.get("好奇", 0) + 0.05
    if "谨慎" in v and "风险" in cons: cons["风险"] = cons["风险"] - 0.05
    if "义气" in v: cons["社交"] = cons.get("社交", 0) + 0.05
    return cons
