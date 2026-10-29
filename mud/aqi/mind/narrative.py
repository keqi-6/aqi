"""叙事身份：把经历编成“我是谁”——统一存 store（ns=self）。

- 章节：这一段在做什么（kind=chapter）
- 价值：从长期行为/反思里长出来的优先项（kind=value）
- 自我故事：最近几章连起来的一句（kind=self_story）

读频率高（selfstate/决策），所以带 5 秒进程内缓存；写入时失效。
"""
import json
import sys
import time

sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import store as S
from aqi.memory import facade

NS = "self"
TTL = 5.0
_CACHE = {"ts": 0.0, "d": None}


def _rows(kind):
    c = S._conn()
    rows = c.execute(
        "SELECT id,text,meta FROM docs WHERE ns=? AND kind=? AND status='active' ORDER BY id",
        (NS, kind)).fetchall()
    c.close()
    return rows


def _invalidate():
    _CACHE["d"] = None


def load():
    now = time.time()
    if _CACHE["d"] is not None and now - _CACHE["ts"] < TTL:
        return _CACHE["d"]
    chapters = []
    for _i, t, m in _rows("chapter"):
        try:
            meta = json.loads(m or "{}")
        except Exception:
            meta = {}
        chapters.append({"title": meta.get("display") or t, "ts": float(meta.get("ts") or 0)})
    values = []
    for _i, t, _m in _rows("value"):
        try:
            _mm = json.loads(_m or "{}")
        except Exception:
            _mm = {}
        values.append(_mm.get("display") or t)
    story_rows = _rows("self_story")
    story = ""
    if story_rows:
        try:
            story = (json.loads(story_rows[-1][2] or "{}") or {}).get("display") or story_rows[-1][1]
        except Exception:
            story = story_rows[-1][1]
    d = {"chapters": chapters[-12:], "values": values[-5:],
         "self_story": story, "ts": now}
    _CACHE.update({"ts": now, "d": d})
    return d


def _put_once(kind, text, meta=None):
    # store 的去重键是 (ns, text)；不同 kind 可能同文，所以 key 带 kind 前缀
    key = f"{kind}:{text}"
    meta = dict(meta or {})
    meta["display"] = str(text)
    c = S._conn()
    r = c.execute("SELECT id FROM docs WHERE ns=? AND text=? AND status='active'",
                  (NS, key)).fetchone()
    c.close()
    if r:
        return r[0]
    return facade.put(NS, key, kind=kind, meta=meta, source="narrative",
                 importance=0.7, world="")


def save(d):
    d = d or {}
    for ch in d.get("chapters") or []:
        t = str(ch.get("title") or "").strip()
        if t:
            _put_once("chapter", t, {"ts": ch.get("ts") or time.time()})
    for v in d.get("values") or []:
        v = str(v).strip()
        if v:
            _put_once("value", v)
    if d.get("self_story"):
        _put_once("self_story", str(d["self_story"]), {"ts": time.time()})
    _invalidate()
    return load()


def _values(chapter, traits, insights):
    text = " ".join([str(chapter or "")] + list(traits or [])
                    + [str(i.get("thought", "")) for i in (insights or [])])
    out = []
    for k, words in {
        "好奇": ("好奇", "看看", "探", "新地方"),
        "谨慎": ("谨慎", "先看", "稳", "别急"),
        "义气": ("义气", "帮", "答应", "朋友"),
        "自立": ("自己", "讨生活", "不靠"),
        "从容": ("不急", "慢慢", "从容"),
    }.items():
        if any(w in text for w in words):
            out.append(k)
    return out[:4]


def update(chapter="", traits=None, insights=None, values=None):
    """values 由 LLM 给（reflect3）；没给时才退回词表兜底。"""
    ch = str(chapter or "").strip()[:30]
    if ch:
        _put_once("chapter", ch, {"ts": time.time()})
    if values is not None:
        vals = [str(v).strip() for v in (values or []) if str(v).strip()][:4]
    else:
        vals = _values(ch, traits or [], insights or [])
    for v in vals:
        _put_once("value", v)
    _invalidate()
    d = load()
    chs = [c["title"] for c in (d.get("chapters") or [])[-3:]]
    if chs:
        _put_once("self_story", " → ".join(chs), {"ts": time.time()})
    _invalidate()
    return load()


def brief():
    d = load()
    if not d.get("chapters") and not d.get("values"):
        return ""
    parts = []
    if d.get("self_story"):
        parts.append("过去这一路（旧）：" + d["self_story"])
    if d.get("values"):
        parts.append("你看重：" + "、".join(d["values"]))
    return "；".join(parts)


def value_weight(cons, world=None):
    v = set(load().get("values") or [])
    if not cons or not v:
        return cons
    if "好奇" in v:
        cons["好奇"] = cons.get("好奇", 0) + 0.05
    if "谨慎" in v and "风险" in cons:
        cons["风险"] = cons["风险"] - 0.05
    if "义气" in v:
        cons["社交"] = cons.get("社交", 0) + 0.05
    return cons
