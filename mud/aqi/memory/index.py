"""长期记忆的"索引"：开头只给名字+一句话，细节按需再查（airi 的做法）。
索引来自 facts / notes / self，按重要度和新近取前 N 条。
"""
import sys, time, re
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "memory_index"

def build(n=10):
    rows = []
    try:
        import sqlite3
        from aqi.core import store as S
        c = sqlite3.connect(S.DB)
        for ns, w in (("facts", 1.0), ("notes", 0.8), ("self", 0.9)):
            for text, kind, imp, upd in c.execute(
                    f"SELECT text,kind,importance,updated FROM docs WHERE ns=? AND status='active' "
                    f"ORDER BY importance DESC, updated DESC LIMIT ?", (ns, n)):
                if not text or len(text) < 4: continue
                if any(k in str(text) for k in ("还没修好", "长期记忆", "插件", "程序", "系统", "世界书", "指代", "接入")):
                    continue
                name = re.split(r"[：:，,。；;]", str(text))[0][:10] or str(text)[:10]
                try:
                    ts = S._ts(upd)
                    age_days = max(0.0, (time.time() - ts) / 86400.0)
                    recency = max(0.0, 1.0 - age_days / 30.0)
                except Exception:
                    recency = 0.0
                rows.append({"name": name, "desc": str(text)[:52],
                             "w": imp * w + 0.2 * recency})
        c.close()
    except Exception:
        pass
    rows.sort(key=lambda r: -r["w"])
    out, seen = [], set()
    for r in rows:
        key = r["desc"][:12]
        if key in seen: continue
        seen.add(key); out.append({"name": r["name"], "desc": r["desc"]})
        if len(out) >= n: break
    runtime.save(KEY, {"items": out, "ts": time.time()})
    return out

def load():
    d = runtime.load(KEY, {})
    if not d.get("items"): return []
    if time.time() - d.get("ts", 0) > 24 * 3600:
        return d.get("items")  # 过期也先用，夜间会重建
    return d["items"]

def block(n=8):
    items = load()[:n]
    return "；".join(f"{i['name']}：{i['desc']}" for i in items)

if __name__ == "__main__":
    print(block())
