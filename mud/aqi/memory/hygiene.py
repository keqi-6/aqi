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

def _cos(a, b):
    if not a or not b: return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5; nb = sum(y * y for y in b) ** 0.5
    return dot / (na * nb + 1e-9)

def semantic(dry_run=False, threshold=0.95, ns_list=("facts", "notes")):
    """字面不同、意思近似的合并（本地嵌入）。服务不可用就跳过。"""
    c = sqlite3.connect(S.DB, timeout=30); stats = {"semantic": 0}
    for ns in ns_list:
        rows = c.execute("SELECT id,text,importance,created FROM docs WHERE ns=? AND status='active' ORDER BY created DESC LIMIT 240", (ns,)).fetchall()
        kept = []  # (id, vec, imp, created)
        for i, text, imp, created in rows:
            v = S.embed(str(text)[:300], timeout=1.0)
            if not v: continue
            dup = None
            for j, jv, jimp, jc in kept:
                if _cos(v, jv) >= threshold:
                    dup = (j, jimp, jc); break
            if dup:
                if (float(imp or 0), float(created or 0)) > (dup[1] or 0, dup[2] or 0):
                    if not dry_run: c.execute("UPDATE docs SET status='invalid', supersedes=? WHERE id=?", (i, dup[0]))
                else:
                    if not dry_run: c.execute("UPDATE docs SET status='invalid', supersedes=? WHERE id=?", (dup[0], i))
                stats["semantic"] += 1
            else:
                kept.append((i, v, float(imp or 0), float(created or 0)))
    if not dry_run: c.commit()
    c.close(); return stats

def clean_provenance(dry_run=False):
    """事实必须带世界来源；群聊/编造地点不留在游戏事实里。"""
    c = sqlite3.connect(S.DB, timeout=30)
    bad = [
        "text LIKE '%镇东%'", "text LIKE '%墙根%'",
        "(world='' AND (text LIKE '%老师%' OR text LIKE '%手机%' OR text LIKE '%群里%' OR text LIKE '%柯祁%' OR text LIKE '%聊天%'))",
        "(world='' AND (text LIKE '%程序%' OR text LIKE '%系统%' OR text LIKE '%插件%' OR text LIKE '%世界书%'))",
    ]
    n = 0
    for cond in bad:
        if dry_run:
            n += c.execute("SELECT count(*) FROM docs WHERE ns IN ('facts','self') AND status='active' AND " + cond).fetchone()[0]
        else:
            n += c.execute("UPDATE docs SET status='invalid' WHERE ns IN ('facts','self') AND status='active' AND " + cond).rowcount
    if not dry_run: c.commit()
    c.close(); return {"provenance": n}

def run(dry_run=False):
    c = sqlite3.connect(S.DB, timeout=30)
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
        # access 是 JSON 列表文本；旧 SQL 直接和数字比较，导致衰减从未生效。
        # 另外 LLM 判断过的记忆不由程序阈值删（与 consolidate 一致）。
        q = ("UPDATE docs SET status='invalid' WHERE ns=? AND status='active' "
             "AND created < ? AND importance < ? "
             "AND COALESCE(json_array_length(access),0) < ? "
             "AND COALESCE(source,'') NOT LIKE 'llm.%' "
             "AND COALESCE(source,'') <> 'reflect3'")
        if not dry_run:
            cur = c.execute(q, (ns, cutoff, rule["imp"], rule["access"]))
            stats["decay"] += max(0, cur.rowcount)
        else:
            _dq = q.replace("UPDATE docs SET status='invalid'", "SELECT count(*) FROM docs")
            stats["decay"] += c.execute(_dq, (ns, cutoff, rule["imp"], rule["access"])).fetchone()[0]
    # 时间戳缺失的旧记录补上时间，避免永远不衰减
    if not dry_run:
        c.execute("UPDATE docs SET created=updated WHERE status='active' AND (created IS NULL OR created=0) AND updated>0")
    if not dry_run: c.commit()
    c.close()
    # 不同阶段各自开连接，避免自己锁自己
    stats.update(clean_provenance(dry_run=dry_run))
    stats.update(semantic(dry_run=dry_run))
    return stats

if __name__ == "__main__":
    import json
    print(json.dumps(run(dry_run="--dry" in sys.argv), ensure_ascii=False))
