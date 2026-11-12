"""程序性记忆：命令 → 效果与成败，存进 unified store 的 skills 命名空间。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
import os as _os, sys as _sys
from aqi.core.paths import MUD
import json, os, re, sqlite3, time
from aqi.core import store as S
from aqi.memory import facade
from aqi.memory.action_words import expand

NS = "skills"
from aqi.core.paths import rt
LEGACY = rt("skills.json")

def _all():
    c = sqlite3.connect(S.DB)
    rows = c.execute("SELECT id,text,kind,meta,conf FROM docs WHERE ns=? AND status='active'", (NS,)).fetchall()
    c.close()
    out = []
    for i, text, kind, meta, conf in rows:
        try: m = json.loads(meta or "{}")
        except Exception: m = {}
        out.append({"id": i, "cmd": text, "effect": kind or m.get("effect", ""),
                    "ok": int(m.get("ok", 0)), "fail": int(m.get("fail", 0)),
                    "macro": m.get("macro", ""), "conf": conf})
    return out

def record(action, effect, ok):
    action = (action or "").strip()
    if not action: return None
    c = sqlite3.connect(S.DB)
    row = c.execute("SELECT id,meta,kind FROM docs WHERE ns=? AND text=?", (NS, action)).fetchone()
    if row:
        i, meta, kind = row
        try: m = json.loads(meta or "{}")
        except Exception: m = {}
        m["ok" if ok else "fail"] = int(m.get("ok" if ok else "fail", 0)) + 1
        if effect: m["effect"] = effect
        conf = max(0.1, min(1.0, 0.5 + 0.1 * (m.get("ok", 0) - m.get("fail", 0))))
        c.close(); facade.update(i, meta=m, kind=effect or kind, conf=conf); return i
    i = facade.put(NS, action, kind=effect or "", world="mud",
              meta={"ok": 1 if ok else 0, "fail": 0 if ok else 1, "effect": effect or ""},
              conf=0.6 if ok else 0.4, importance=0.6)
    c.close(); return i

def _tok(s):
    return set(re.findall(r"[\w\u4e00-\u9fa5]{2,}", str(s)))

def embed_all():
    """给技能补向量（本地嵌入），用于跨语言/同义检索。"""
    c = sqlite3.connect(S.DB)
    rows = c.execute("SELECT id,text FROM docs WHERE ns=? AND (embedding IS NULL OR embedding='')", (NS,)).fetchall()
    c.close()
    n = 0
    for i, text in rows:
        v = S.embed(text)
        if v:
            S.set_embedding(i, v); n += 1
    return n

def best(effect):
    best, score = None, 0
    for r in _all():
        if r["effect"] == effect and (r["ok"] - r["fail"]) > score:
            best, score = r["cmd"], r["ok"] - r["fail"]
    return best



def import_legacy():
    """把旧的 skills.json 一次性导进来（幂等）。"""
    if not os.path.exists(LEGACY): return 0
    try: d = json.load(open(LEGACY, encoding="utf-8"))
    except Exception: return 0
    n = 0
    for cmd, rec in d.items():
        if not isinstance(rec, dict): continue
        i = facade.put(NS, cmd, kind=rec.get("effect", ""), world="mud",
                  meta={"ok": rec.get("ok", 0), "fail": rec.get("fail", 0),
                        "effect": rec.get("effect", ""), "macro": rec.get("macro", "")},
                  importance=0.6)
        n += 1 if i else 0
    return n

if __name__ == "__main__":
    print("已导入:", import_legacy())
    print("样例:", _all()[:2])
