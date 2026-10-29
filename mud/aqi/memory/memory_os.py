"""记忆调度（照 MemoryOS / Mem0 / sleep-time 的思路做精简版）：
- 热度：访问次数 + 重要性 + 新近，决定留在"工作记忆"里的东西
- 整理：每天把流水事件蒸馏成几条事实/领悟（空闲时做，省 token）
- 降冷：低热度旧流水逐步让位，不占检索
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json, math, sqlite3, sys, time
sys.path.insert(0, MUD + "")
from aqi.core import store as S
from aqi.memory import facade

DECAY_DAYS = 14.0

def _rows(ns="events", world=None):
    c = sqlite3.connect(S.DB)
    if world:
        rows = c.execute("SELECT id,text,importance,created,access FROM docs WHERE ns=? AND status='active' AND world=?",
                         (ns, world)).fetchall()
    else:
        rows = c.execute("SELECT id,text,importance,created,access FROM docs WHERE ns=? AND status='active'", (ns,)).fetchall()
    c.close()
    return rows

def heat(row, now=None):
    _, text, imp, created, access = row
    now = now or time.time()
    try: acc = len(json.loads(access or "[]"))
    except Exception: acc = 0
    try: created = S._ts(created) if not isinstance(created, (int, float)) else created
    except Exception: created = now
    age_d = max(0.0, (now - (created or now)) / 86400.0)
    return math.log(1 + acc) + 2.0 * float(imp or 0.5) - 0.15 * age_d

def working(k=12, ns="events", world=None):
    rows = _rows(ns, world)
    scored = sorted(((heat(r), r) for r in rows), key=lambda x: -x[0])
    return [{"id": r[0], "text": r[1][:100], "heat": round(h, 2)} for h, r in scored[:k]]

def cold_out(days=DECAY_DAYS, ns="events", dry=True):
    """把低热度、太老的流水降级（importance 降到 0.1，检索排序自然靠后）。"""
    now = time.time(); n = 0
    c = sqlite3.connect(S.DB)
    for r in _rows(ns):
        h = heat(r, now)
        try:
            age_ok = (now - (r[3] or now)) > days * 86400
        except Exception:
            age_ok = False
        if h < 0.6 and age_ok:
            n += 1
            if not dry:
                _src = c.execute("SELECT source FROM docs WHERE id=?", (r[0],)).fetchone()
                _s0 = str((_src or [""])[0] or "")
                # LLM 判断过的记忆由它自己决定去留，不由程序降冷
                if _s0.startswith("llm.") or _s0 == "reflect3":
                    continue
                c.execute("UPDATE docs SET importance=0.1 WHERE id=?", (r[0],))
    c.commit(); c.close()
    return n

def summarize_day(day=None, max_items=60, world="mud"):
    """把某天的经历蒸馏成几条可检索的事实（一趟 LLM，空闲时跑）。"""
    from aqi.core import llmcfg
    day = day or time.strftime("%m-%d")
    items = []
    rows = [r for r in _rows() if _world_of(r[0]) == world]
    for r in rows:
        try:
            t = time.strftime("%m-%d", time.localtime(r[3] or 0))
        except Exception:
            continue
        if t == day and len(items) < max_items:
            items.append(r[1][:80])
    if len(items) < 5:
        return []
    sys_p = ("把下面这些经历压缩成 3~6 条第一人称的短句，只保留值得记住的："
             "学会的事、去处、人、教训。不要流水账，不要编。每行一条，不加编号。")
    out = llmcfg.ask_system(sys_p, "\n".join(items), temp=0.3, max_tokens=300, module="memory_os")
    facts = [l.strip(" -·•") for l in out.splitlines() if len(l.strip()) > 4][:6]
    for f in facts:
        facade.put("facts", f, kind="整理", source="memory_os", conf=0.7, importance=0.7)
        facade.put("self", f, kind="insight", importance=0.65)
    return facts

def _world_of(i):
    try:
        c = sqlite3.connect(S.DB); w = c.execute("SELECT world FROM docs WHERE id=?", (i,)).fetchone(); c.close()
        return w[0] if w else ""
    except Exception:
        return ""

def promote(k=8, world="mud", dry=True):
    """晋升：工作记忆里最热的那几条，提炼成长期事实，原事件降权。"""
    from aqi.core import llmcfg
    rows = sorted(((heat(r), r) for r in _rows()), key=lambda x: -x[0])
    picked = []
    for h, r in rows:
        try: meta = json.loads((S.get(r[0]) or {}).get("meta") or "{}")
        except Exception: meta = {}
        if meta.get("promoted"): continue
        if (S.get(r[0]) or {}).get("world") != world: continue
        picked.append((h, r))
        if len(picked) >= k: break
    if len(picked) < 3: return []
    items = [r[1][:80] for _, r in picked]
    sys_p = ("把下面几条经历提炼成 2~3 条第一人称的长期记忆，只留以后还用得上的："
             "本事、规律、去处、人。每行一条，不加编号。")
    out = llmcfg.ask_system(sys_p, "\n".join(items), temp=0.3, max_tokens=200, module="memory_os")
    facts = [l.strip(" -·•") for l in out.splitlines() if len(l.strip()) > 4][:3]
    if not dry:
        for f in facts:
            facade.put("facts", f, kind="晋升", source="memory_os", conf=0.7, importance=0.75, world=world)
        for _, r in picked:
            S.set_meta(r[0], {"promoted": True})
            S.set_meta(r[0], {"promoted_at": time.strftime("%m-%d %H:%M")})
    return facts


def _spent():
    try:
        import budget
        _, _, _, spent = budget.total()
        return spent
    except Exception:
        return 0.0

def run(dry=True, do_llm=True):
    cold = cold_out(dry=dry)
    out = []
    if do_llm and _spent() >= 0.8:
        print(f"今日已花 {_spent():.2f} 元，跳过蒸馏/晋升，只做降冷")
        do_llm = False
    try:
        from aqi.memory import skills
        skills.embed_all()
    except Exception:
        pass
    if do_llm:
        for w in ("mud", "qq"):
            try: out += summarize_day(world=w)
            except Exception as e: out.append(f"{w} 整理失败: {e}")
    try:
        from aqi.memory import skills
        skills.embed_all()
    except Exception:
        pass
    if do_llm:
        for w in ("mud", "qq"):
            try: out += promote(world=w, dry=dry)
            except Exception as e: out.append(f"{w} 晋升失败: {e}")
    print(f"降冷 {cold} 条；蒸馏/晋升 {len(out)} 条")
    for f in out: print("  -", f)
    return {"cold": cold, "facts": out}

if __name__ == "__main__":
    run(dry="--commit" not in sys.argv, do_llm="--no-llm" not in sys.argv)
