"""配方（airi 的 recipe）：有名字、用途、步骤，索引常驻、步骤按需。
比裸命令串更像"经验"，也省提示词。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import store as S
from aqi.memory import facade
from aqi.core.num import num

NS = "recipes"

def _pre_ok(pre, state, world):
    """配方的前置条件：不满足就不该被想起。"""
    if not pre: return True
    state = state or {}; world = world or {}
    loc = str(state.get("location") or "")
    inv = [str(x).lower() for x in (state.get("inventory") or [])]
    hp = state.get("hp_num") or {}
    drv = world.get("drives") or {}
    need = pre.get("need")
    if need == "water":
        if not ((drv.get("口渴") or 0) > 0.2 or num(hp, "water") < 180): return False
    elif need == "food":
        if not ((drv.get("饥饿") or 0) > 0.15 or num(hp, "food") < 200): return False
    elif need == "sleep":
        if (drv.get("困") or 0) < 0.5: return False
    kind = pre.get("loc_kind")
    if kind:
        want = "sleep" if kind in ("inn", "sleep") else kind
        try:
            from aqi.world import places
            known_rooms = places.known(want, last=False) or []
        except Exception:
            known_rooms = []
        here_mark = world.get(f"{kind}_here") == loc or (
            kind in ("inn", "sleep") and world.get("sleep_here") == loc)
        if not (loc in known_rooms or here_mark):
            return False
    for it in (pre.get("items") or []):
        if str(it).lower() not in inv: return False
    return True

def save(name, purpose, steps, background=False, source="learn", pre=None, abs_steps=None):
    name = str(name).strip()[:20]
    steps = [str(s).strip() for s in (steps or []) if str(s).strip()]
    if not name or len(steps) < 2: return None
    old = next((r for r in all() if r["name"] == name), None)
    meta = {"purpose": str(purpose)[:60], "steps": steps, "background": bool(background),
            "ok": (old or {}).get("ok", 0), "fail": (old or {}).get("fail", 0),
            "source": source, "pre": pre or (old or {}).get("pre") or {},
            "abs": abs_steps or (old or {}).get("abs") or []}
    if old:
        # 同名配方要真的更新步骤，不能只更新时间
        import sqlite3, json
        c = sqlite3.connect(S.DB, timeout=30)
        c.execute("UPDATE docs SET meta=?, importance=MAX(importance,0.7), status='active' WHERE id=?",
                  (json.dumps(meta, ensure_ascii=False), old["id"]))
        c.commit(); c.close(); return old["id"]
    return facade.put(NS, name, kind="recipe", meta=meta, importance=0.7, world="mud")

def all():
    import sqlite3, json
    c = sqlite3.connect(S.DB)
    rows = c.execute("SELECT id,text,meta FROM docs WHERE ns=? AND status='active'", (NS,)).fetchall()
    c.close()
    out = []
    for i, name, meta in rows:
        try: m = json.loads(meta or "{}")
        except Exception: m = {}
        out.append({"id": i, "name": name, "purpose": m.get("purpose", ""),
                    "steps": m.get("steps") or [], "ok": m.get("ok", 0), "fail": m.get("fail", 0),
                    "background": m.get("background", False), "pre": m.get("pre") or {},
                    "abs": m.get("abs") or []})
    return out

def index(n=6):
    rows = [r for r in all() if r["steps"]]
    rows.sort(key=lambda r: r["ok"], reverse=True)
    return "；".join(f"{r['name']}（{r['purpose'][:16]}）" for r in rows[:n])

def match(query, k=2, state=None, world=None):
    q = str(query or "")
    if not q: return []
    out = []
    for r in all():
        if not r["steps"]: continue
        if (state is not None or world is not None) and not _pre_ok(r.get("pre"), state or {}, world or {}): continue
        stop = set("的了我你他她它在有是和就都也很吗呢吧啊这那个")
        score = sum(1 for ch in set(r["name"] + r["purpose"]) if ch in q and ch not in stop)
        if score >= 1: out.append((score, r))
    out.sort(key=lambda x: -x[0])
    return [r for _, r in out[:k]]

def abstract_for(query, k=1, state=None, world=None):
    out = []
    for r in match(query, k, state, world):
        if r.get("abs"):
            out.append(r["abs"]); continue
        try:
            from aqi.mind import ops
            a = ops.abstract(r.get("steps") or [])
            if a: out.append(a)
        except Exception:
            pass
    return out

def match_steps(query, k=1, state=None, world=None):
    """返回 [[step,...], ...]，供候选/执行直接使用。"""
    return [r["steps"][:4] for r in match(query, k, state, world)]

def steps_for(query, k=2, state=None, world=None):
    return [" ;; ".join(r["steps"]) for r in match(query, k, state, world)]

def compile_from_plans(min_times=2, days=7):
    """夜间：把重复成功的步骤序列编译成配方（全部步骤必须是已知命令）。"""
    import builtins, sqlite3, json, time
    from collections import defaultdict
    ok_verbs = {"north","south","east","west","northeast","northwest","southeast","southwest",
                "up","down","climb","fill","drink","eat","get","ask","look","jq","buy","sell","sleep"}
    groups = defaultdict(list)
    try:
        c = sqlite3.connect(S.DB)
        rows = c.execute("SELECT meta,updated FROM docs WHERE ns='plans' AND status='active' AND updated>?",
                         (time.time() - days * 86400,)).fetchall()
        c.close()
        for meta, _ in rows:
            try: m = json.loads(meta or "{}")
            except Exception: continue
            if m.get("source") != "task": continue
            steps = tuple(m.get("steps") or [])
            if 2 <= len(steps) <= 4 and builtins.all(str(x).split()[0].lower() in ok_verbs for x in steps):
                groups[steps].append(m.get("goal", ""))
    except Exception:
        return []
    out = []
    for steps, goals in groups.items():
        if len(goals) < min_times: continue
        goal = max(set(goals), key=goals.count) or "这样做成过"
        name = goal[:12] or (" → ".join(steps))[:12]
        if save(name, goal[:50], list(steps), background=True, source="reflection"):
            out.append(name)
    return out

if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for r in all():
            print(f"{r['name']}（{r['purpose']}）: " + " → ".join(r["steps"]))
    elif cmd == "add" and len(sys.argv) >= 5:
        save(sys.argv[2], sys.argv[3], sys.argv[4:], source="manual")
        print("已保存:", sys.argv[2])
    else:
        print("用法: recipes.py list | add <名字> <用途> <步骤...>")

def note_result(name, ok):
    import sqlite3, json
    c = sqlite3.connect(S.DB)
    row = c.execute("SELECT id,meta FROM docs WHERE ns=? AND text=?", (NS, name)).fetchone()
    if row:
        i, meta = row
        try: m = json.loads(meta or "{}")
        except Exception: m = {}
        m["ok" if ok else "fail"] = m.get("ok" if ok else "fail", 0) + 1
        c.execute("UPDATE docs SET meta=? WHERE id=?", (json.dumps(m, ensure_ascii=False), i))
        c.commit()
    c.close()
