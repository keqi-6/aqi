"""角色卡：她的“现在是什么样的人”——统一存 store（ns=self）。

core（不易变）/ grown（长出来的：性子、习惯、规矩、牵挂）/ chapter（这一章）。
读频率高（utility 每步、persona_live 每消息），所以带 5 秒进程内缓存；
写入时失效。不再维护 card.json。
"""
import json
import sys
import time

from aqi.core import store as S
from aqi.memory import facade
from aqi.core.paths import INSTANCE

NS = "self"
TTL = 5.0
_CACHE = {"ts": 0.0, "d": None}

DEFAULT = {
    "core": {"name": "阿栖", "identity": "一个在江湖里自己讨生活的女侠，也活在 QQ 群里",
             "voice": "短句，现代口语的骨架，掺一点旧词和旧节奏；不端江湖腔，也不装网友；冷一点，偶尔损人"},
    "grown": {"traits": [], "habits": [], "rules": [], "bonds": []},
    "chapter": "",
    "updated": 0,
}
if INSTANCE:
    DEFAULT["core"] = {
        "name": "阿栖",
        "identity": "初入这个文字游戏世界，尚无私人经历。好奇、愿意交往、重视自主；有基本自保倾向，也愿为在意的事情冒险。",
        "voice": "自然、简短地表达自己的想法；不知道的事就说不知道。",
    }
VOICE = (
    "短句，常省主语，句末一般不加句号。"
    "骨架是现代口语，掺一点旧词和旧节奏（不必、倒也不、免得、罢了），不堆四字成语。"
    "不端江湖腔，也不装网友；不解释、不总结、不排比、不卖萌；网络词能用，但不硬凑梗。"
    "对熟人可以损两句，对生人留三分。聊游戏也用这套，只是内容在江湖。"
    "短句为主；话多时最多分两条，能一句说完就一句，不为了分段而分段。"
)
EXAMPLES = ["桥头站着，看水里有没有鱼", "也不是山里。桥头就算城外了，走两步还是街", "顺啥，我这还没落地呢"]
GROWN = ("traits", "habits", "rules", "bonds")


def _rows(kind):
    c = S._conn()
    rows = c.execute(
        "SELECT id,text,meta FROM docs WHERE ns=? AND kind=? AND status='active' ORDER BY id",
        (NS, kind)).fetchall()
    c.close()
    return rows


def _invalidate():
    _CACHE["d"] = None


def _put(kind, key, meta):
    c = S._conn()
    r = c.execute("SELECT id FROM docs WHERE ns=? AND text=? AND status='active'",
                  (NS, key)).fetchone()
    c.close()
    if r:
        S.set_meta(r[0], meta)
        return r[0]
    return facade.put(NS, key, kind=kind, meta=meta, source="card", importance=0.7, world="")


def load():
    now = time.time()
    if _CACHE["d"] is not None and now - _CACHE["ts"] < TTL:
        return _CACHE["d"]
    d = json.loads(json.dumps(DEFAULT))
    rows = _rows("card_core")
    if rows:
        try:
            d["core"].update(json.loads(rows[0][2] or "{}").get("core") or {})
        except Exception:
            pass
    for k in GROWN:
        arr = []
        for _i, _t, m in _rows("card_" + k):
            try:
                mm = json.loads(m or "{}")
            except Exception:
                mm = {}
            arr.append(mm.get("display") or _t)
        d["grown"][k] = arr[-8:]
    ch = _rows("card_chapter")
    if ch:
        try:
            d["chapter"] = json.loads(ch[-1][2] or "{}").get("chapter", "")
        except Exception:
            pass
    d["updated"] = now
    _CACHE.update({"ts": now, "d": d})
    return d


def save(d):
    d = d or {}
    _put("card_core", "card:core", {"core": d.get("core") or DEFAULT["core"]})
    for k in GROWN:
        _sync_kind(k, list((d.get("grown") or {}).get(k) or []))
    if d.get("chapter"):
        _put("card_chapter", "card:chapter", {"chapter": str(d["chapter"])[:20]})
    _invalidate()
    return load()


def _sync_kind(kind, arr):
    arr = [str(x).strip()[:60] for x in arr if str(x).strip()][-8:]
    keep = {f"card_{kind}:{x}" for x in arr}
    c = S._conn()
    for i, t, _m in _rows("card_" + kind):
        if t not in keep:
            facade.invalidate(i, "card sync", conn=c)
    c.commit()
    c.close()
    for x in arr:
        _put("card_" + kind, f"card_{kind}:{x}", {"display": x})
    _invalidate()
    return arr


def add(kind, text, cap=8):
    text = str(text).strip()[:60]
    if not text:
        return None
    d = load()
    arr = list(d["grown"].get(kind) or [])
    if text in arr:
        return None
    arr.append(text)
    _sync_kind(kind, arr[-cap:])
    return text


def set_traits(items, cap=8):
    return _sync_kind("traits", list(items or [])[-cap:])


def summary(n=3):
    d = load()
    g = d.get("grown") or {}
    parts = []
    if d.get("chapter"):
        parts.append("这一章：" + d["chapter"])
    if g.get("traits"):
        parts.append("性子：" + "；".join(g["traits"][-n:]))
    if g.get("habits"):
        parts.append("习惯：" + "；".join(g["habits"][-n:]))
    if g.get("rules"):
        parts.append("规矩：" + "；".join(g["rules"][-2:]))
    if g.get("bonds"):
        parts.append("牵挂：" + "；".join(g["bonds"][-2:]))
    return "\n".join(parts)


TRAIT_WEIGHTS = [
    (("谨慎", "胆小", "小心"), {"风险": 1.8, "探索": 0.7}),
    (("好奇", "爱逛", "闲不住"), {"探索": 1.5, "未知": 1.5}),
    (("急性子", "急躁"), {"重复": 1.5, "节奏": 1.2}),
    (("自律", "规律", "稳"), {"整备": 1.4, "习惯": 1.3}),
    (("心软", "重情"), {"社交": 1.4, "在意的人": 1.2}),
]


def weights():
    d = load()
    g = d.get("grown") or {}
    text = " ".join((g.get("traits") or []) + (g.get("habits") or []) + (g.get("rules") or []))
    w = {}
    for keys, ws in TRAIT_WEIGHTS:
        if any(k in text for k in keys):
            for k, v in ws.items():
                w[k] = max(w.get(k, 1.0), v)
    return w


def merge_delta(delta):
    if not isinstance(delta, dict):
        return load()
    for k in GROWN:
        for x in (delta.get(k) or [])[:2]:
            try:
                add(k, x)
            except Exception:
                pass
    if delta.get("chapter"):
        _put("card_chapter", "card:chapter", {"chapter": str(delta["chapter"])[:20]})
        _invalidate()
    return load()


def persona():
    d = load()
    core = dict(d.get("core") or {})
    grown = {k: list((d.get("grown") or {}).get(k) or []) for k in GROWN}
    text = "；".join(x for x in (core.get("identity"), core.get("voice"), summary(5)) if x)
    return {"core": core, "grown": grown, "chapter": d.get("chapter", ""), "text": text}


def sync_state():
    d = load()
    from aqi.core import runtime
    st = runtime.load("state", {}) or {}
    st["traits"] = list((d.get("grown") or {}).get("traits") or [])[-8:]
    st["persona_chapter"] = d.get("chapter", "")
    st["persona_source"] = "card"
    runtime.save("state", st)
    return st


def register(surface=""):
    if INSTANCE:
        return load()["core"]["voice"]
    return VOICE


def examples():
    if INSTANCE:
        return ""
    return "；".join(f"「{x}」" for x in EXAMPLES)


if __name__ == "__main__":
    print(summary())
