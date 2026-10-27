"""程序性记忆：命令 → 效果与成败，存进 unified store 的 skills 命名空间。"""
import json, os, re, sqlite3, time
from aqi.core import store as S
from aqi.memory.action_words import expand

NS = "skills"
LEGACY = "/opt/qqbot/mud/skills.json"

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
        c.execute("UPDATE docs SET meta=?, kind=?, conf=?, updated=? WHERE id=?",
                  (json.dumps(m, ensure_ascii=False), effect or kind,
                   max(0.1, min(1.0, 0.5 + 0.1 * (m.get("ok", 0) - m.get("fail", 0)))), time.time(), i))
        c.commit(); c.close(); return i
    i = S.put(NS, action, kind=effect or "", world="mud",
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

def retrieve(desc, k=3):
    """混合检索：关键词 + 向量（本地嵌入），过滤掉失败多于成功的。"""
    out, seen = [], set()
    try:
        for h in S.query(NS, desc, k=k * 3, min_conf=0.0, world="mud"):
            d = S.get(h["id"]) or {}
            meta = d.get("meta") or {}
            ok, fail = int(meta.get("ok", 0)), int(meta.get("fail", 0))
            if ok < 1 or ok / max(1, ok + fail) < 0.3: continue
            if h["text"] in seen: continue
            seen.add(h["text"]); out.append(h["text"])
    except Exception:
        pass
    if len(out) < k:  # 词面 + 动作词表兜底
        words = _tok(desc) | expand(desc); scored = []
        for r in _all():
            if r["ok"] <= r["fail"] or r["cmd"] in seen: continue
            n = len(words & _tok(r["cmd"] + " " + r["effect"]))
            if n: scored.append((n, r["cmd"]))
        scored.sort(reverse=True)
        out += [a for _, a in scored[: k - len(out)]]
    return out[:k]

def best(effect):
    best, score = None, 0
    for r in _all():
        if r["effect"] == effect and (r["ok"] - r["fail"]) > score:
            best, score = r["cmd"], r["ok"] - r["fail"]
    return best

def remember_macro(name, effect, macro):
    return S.put(NS, "MACRO:" + name[:12], kind=effect or "", world="mud",
                 meta={"macro": macro, "ok": 1, "fail": 0, "effect": effect or ""}, importance=0.7)

def macro_for(desc, k=1):
    words = _tok(desc)
    cands = []
    for r in _all():
        if not r["cmd"].startswith("MACRO:") or r["ok"] < 1: continue
        n = len(words & _tok(r["cmd"] + " " + r["effect"]))
        if n: cands.append((n, r["macro"]))
    cands.sort(reverse=True)
    return [x for s, m in cands[:k] for x in m.split(";;") if x.strip()] if cands else None

def import_legacy():
    """把旧的 skills.json 一次性导进来（幂等）。"""
    if not os.path.exists(LEGACY): return 0
    try: d = json.load(open(LEGACY, encoding="utf-8"))
    except Exception: return 0
    n = 0
    for cmd, rec in d.items():
        if not isinstance(rec, dict): continue
        i = S.put(NS, cmd, kind=rec.get("effect", ""), world="mud",
                  meta={"ok": rec.get("ok", 0), "fail": rec.get("fail", 0),
                        "effect": rec.get("effect", ""), "macro": rec.get("macro", "")},
                  importance=0.6)
        n += 1 if i else 0
    return n

if __name__ == "__main__":
    print("已导入:", import_legacy())
    print("样例:", _all()[:2])
