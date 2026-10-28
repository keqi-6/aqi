"""记忆卫生：去重 + 衰减，夜间可重复执行。
- 同一件事重复写 → 只留一条（新的/重要的）
- 低价值旧事件/笔记/计划 → 衰减
- 不碰 self（人格经历）和 skills（程序记忆）
"""
import sys, re, time, sqlite3
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import store as S

DEDUPE_NS = ("events", "facts", "notes", "plans")
DECAY = {
    "events": {"days": 14, "imp": 0.55, "access": 2},
    "facts":  {"days": 120, "imp": 0.40, "access": 3},
    "notes":  {"days": 60, "imp": 0.40, "access": 3},
    "plans":  {"days": 7, "imp": 0.60, "access": 1},
}

def _norm(t):
    t = str(t or "").lower()
    t = re.sub(r"[^\u4e00-\u9fa5a-z0-9]", "", t)
    return t[:80]

def run(dry_run=False):
    c = sqlite3.connect(S.DB)
    stats = {"dedupe": 0, "decay": 0}
    now = time.time()
    # 去重
    for ns in DEDUPE_NS:
        rows = c.execute("SELECT id,text,importance,access,created FROM docs WHERE ns=? AND status='active' ORDER BY created DESC", (ns,)).fetchall()
        seen = {}
        for i, text, imp, access, created in rows:
            k = _norm(text)
            if not k: continue
            if k in seen:
                keep = seen[k]
                # 保留更重要/更新的一条，其余作废
                if (float(imp or 0), float(created or 0)) > keep[0]:
                    if not dry_run: c.execute("UPDATE docs SET status='invalid', supersedes=? WHERE id=?", (i, keep[1]))
                    seen[k] = ((float(imp or 0), float(created or 0)), i)
                else:
                    if not dry_run: c.execute("UPDATE docs SET status='invalid', supersedes=? WHERE id=?", (keep[1], i))
                stats["dedupe"] += 1
            else:
                seen[k] = ((float(imp or 0), float(created or 0)), i)
    # 衰减
    for ns, rule in DECAY.items():
        cutoff = now - rule["days"] * 86400
        q = ("UPDATE docs SET status='invalid' WHERE ns=? AND status='active' "
             "AND created < ? AND importance < ? AND access < ?")
        if not dry_run:
            cur = c.execute(q, (ns, cutoff, rule["imp"], rule["access"]))
            stats["decay"] += max(0, cur.rowcount)
        else:
            stats["decay"] += c.execute(q.replace("UPDATE docs SET status='invalid'", "SELECT count(*) FROM docs"), (ns, cutoff, rule["imp"], rule["access"])).fetchone()[0]
    if not dry_run: c.commit()
    c.close()
    return stats

if __name__ == "__main__":
    import json
    print(json.dumps(run(dry_run="--dry" in sys.argv), ensure_ascii=False))
