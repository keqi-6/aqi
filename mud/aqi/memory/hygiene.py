"""记忆卫生：去重 + 衰减，夜间可重复执行。
- 同一件事重复写 → 只留一条（新的/重要的）
- 低价值旧事件/笔记/计划 → 衰减
- 不碰 self（人格经历）和 skills（程序记忆）
"""
import sys, re, time, sqlite3, json
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import store as S
from aqi.memory import facade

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
                    if not dry_run: facade.invalidate(i, "semantic dup", supersedes=dup[0], conn=c)
                else:
                    if not dry_run: facade.invalidate(dup[0], "semantic dup", supersedes=i, conn=c)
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
            n += facade.invalidate_where("ns IN ('facts','self') AND status='active' AND " + cond)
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
                    if not dry_run: facade.invalidate(i, "dedupe", supersedes=keep[1], conn=c)
                    seen[k] = ((float(imp or 0), float(created or 0)), i)
                else:
                    if not dry_run: facade.invalidate(keep[1], "dedupe", supersedes=i, conn=c)
                stats["dedupe"] += 1
            else:
                seen[k] = ((float(imp or 0), float(created or 0)), i)
    # 衰减
    for ns, rule in DECAY.items():
        cutoff = now - rule["days"] * 86400
        # access 是 JSON 列表文本；旧 SQL 直接和数字比较，导致衰减从未生效。
        # 另外 LLM 判断过的记忆不由程序阈值删（与 consolidate 一致）。
        where = ("ns=? AND status='active' "
                 "AND created < ? AND importance < ? "
                 "AND COALESCE(json_array_length(access),0) < ? "
                 "AND COALESCE(source,'') NOT LIKE 'llm.%' "
                 "AND COALESCE(source,'') <> 'reflect3'")
        if not dry_run:
            stats["decay"] += facade.invalidate_where(where, (ns, cutoff, rule["imp"], rule["access"]), conn=c)
        else:
            _dq = "SELECT count(*) FROM docs WHERE " + where
            stats["decay"] += c.execute(_dq, (ns, cutoff, rule["imp"], rule["access"])).fetchone()[0]
    # 时间戳缺失的旧记录补上时间，避免永远不衰减
    if not dry_run:
        facade.touch_where("status='active' AND (created IS NULL OR created=0) AND updated>0", conn=c)
    if not dry_run: c.commit()
    c.close()
    # 不同阶段各自开连接，避免自己锁自己
    stats.update(clean_provenance(dry_run=dry_run))
    stats.update(semantic(dry_run=dry_run))
    return stats

# ---------------------------------------------------------------- 修正回填（M12）
# 已下线写者的产物：chat/饮水/食物（旧机械写者），in/out（bus_recovery 导入的逐条流水）。
# bus.jsonl 仍是证据流；记忆层只留 LLM 判断过的内容。
RETIRED_KINDS = ("chat", "饮水信息", "食物信息", "in", "out")


def repair(items, dry_run=False, source="repair:mud_raw"):
    """用证据把记忆改对：新写一条，旧条目 invalid + supersedes 指向新条目。

    items: [{old_id, ns, text, kind, meta, importance, world, source}]
    幂等：旧条目已经 invalid（被修正过）或新文本已存在 → 跳过。
    返回 {"repaired", "applied", "new_ids", "skipped"}；dry_run 只统计不写。
    """
    stats = {"repaired": 0, "applied": 0, "new_ids": [], "skipped": 0}
    for it in items or []:
        try:
            old_id = int(it.get("old_id") or 0)
        except Exception:
            stats["skipped"] += 1
            continue
        old = S.get(old_id)
        if not old or old.get("status") != "active":
            stats["skipped"] += 1
            continue
        text = str(it.get("text") or "").strip()
        if not text or text == str(old.get("text") or "").strip():
            stats["skipped"] += 1
            continue
        stats["repaired"] += 1
        if dry_run:
            continue
        meta = dict(it.get("meta") or {})
        meta.setdefault("repaired_from", old_id)
        meta.setdefault("repaired_at", time.time())
        newsrc = it.get("source") or source
        new_id = facade.put(it.get("ns") or old.get("ns") or "events", text,
                            kind=it.get("kind") or old.get("kind") or "",
                            meta=meta, source=newsrc,
                            importance=float(it.get("importance") or 0.7),
                            world=it.get("world") or old.get("world") or "mud")
        if not new_id:
            stats["skipped"] += 1
            continue
        if int(new_id) != old_id:
            c = S._conn()
            c.execute("UPDATE docs SET supersedes=? WHERE id=?", (int(new_id), old_id))
            c.commit(); c.close()
            S.mark_status(old_id, "invalid", "corrected by %d" % int(new_id))
        stats["applied"] += 1
        stats["new_ids"].append(int(new_id))
    return stats


def retire_kinds(kinds=RETIRED_KINDS, dry_run=False, reason="retired writer"):
    """退役已下线写者的产物（chat 流水 / 饮水信息 / 食物信息）。只标状态，不改正文。"""
    c = S._conn()
    marks = ",".join("?" * len(kinds))
    if dry_run:
        n = c.execute("SELECT count(*) FROM docs WHERE status='active' AND kind IN (%s)" % marks,
                      list(kinds)).fetchone()[0]
        c.close()
        return {"retired": n, "applied": 0}
    cur = c.execute("UPDATE docs SET status='invalid', updated=? WHERE status='active' AND kind IN (%s)"
                    % marks, [time.time()] + list(kinds))
    n = cur.rowcount
    c.commit(); c.close()
    return {"retired": int(n), "applied": int(n)}


def _place_rows(kind="water"):
    c = S._conn()
    rows = c.execute("SELECT id,text,meta,source FROM docs WHERE ns='facts' AND kind=? AND status='active'",
                     ("place:" + kind,)).fetchall()
    c.close()
    out = []
    for i, t, m, src in rows:
        try: meta = json.loads(m or "{}")
        except Exception: meta = {}
        out.append({"id": i, "text": t, "room": meta.get("room") or str(t).split("：")[0],
                    "meta": meta, "source": src})
    return out


def resolve_place_contradictions(kind="water", keep=None, dry_run=False):
    """同一房间多条地点事实 → 只留 canonical，其余 supersedes 到 canonical。"""
    keep = keep or {}
    rows = _place_rows(kind)
    by_room = {}
    for r in rows:
        by_room.setdefault(r["room"], []).append(r)
    stats = {"rooms": 0, "retired": 0, "applied": 0}
    c = S._conn()
    for room, items in by_room.items():
        if len(items) < 2:
            continue
        stats["rooms"] += 1
        canon = keep.get(room)
        if canon is None:
            canon = sorted(items, key=lambda r: (_RANK_OF.get(str(r["meta"].get("source") or r["source"]), 0),
                                                 float(r["meta"].get("ts") or 0)))[-1]["id"]
        for r in items:
            if int(r["id"]) == int(canon):
                continue
            stats["retired"] += 1
            if dry_run:
                continue
            c.execute("UPDATE docs SET supersedes=? WHERE id=?", (int(canon), int(r["id"])))
            c.execute("UPDATE docs SET status='invalid', updated=? WHERE id=?", (time.time(), int(r["id"])))
            stats["applied"] += 1
    c.commit(); c.close()
    return stats


def audit():
    """只读审计：给夜间链路出报告，不改任何事实。

    M17：先把 deterministic 的冲突/缺证据/数字串/重复统计跑起来；
    LLM 语义审计以后只作为 suspect 候选，不在这里自动删。
    """
    c = S._conn()
    out = {"status": [], "water_conflicts": [], "water_no_evidence": [],
           "numeric_active": 0, "duplicate_text_groups": 0,
           "active_total": 0}
    for ns, st, n in c.execute(
            "SELECT ns,status,count(*) FROM docs GROUP BY ns,status ORDER BY ns,status"):
        out["status"].append({"ns": ns, "status": st, "n": int(n)})
        if st == "active":
            out["active_total"] += int(n)
    rows = c.execute(
        "SELECT id,text,meta,source FROM docs WHERE ns='facts' AND kind='place:water' AND status='active'").fetchall()
    by_room = {}
    for i, t, m, src in rows:
        try: meta = json.loads(m or "{}")
        except Exception: meta = {}
        room = meta.get("room") or str(t).split("：")[0]
        denied = (meta.get("status") == "denied") or ("不能补水" in str(t))
        by_room.setdefault(room, {"pos": [], "denied": []})
        by_room[room]["denied" if denied else "pos"].append(i)
        if not denied and (not meta.get("what") or not meta.get("evidence")):
            out["water_no_evidence"].append({"id": i, "room": room, "text": str(t)[:50]})
    out["water_conflicts"] = sorted(
        r for r, v in by_room.items() if v["pos"] and v["denied"])
    out["numeric_active"] = c.execute(
        "SELECT count(*) FROM docs WHERE status='active' AND text GLOB '*[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]*'"
    ).fetchone()[0]
    out["duplicate_text_groups"] = c.execute(
        "SELECT count(*) FROM (SELECT text FROM docs WHERE status='active' GROUP BY text HAVING count(*)>1)"
    ).fetchone()[0]
    c.close()
    return out


_RANK_OF = {"confirmed": 3, "suspect": 2, "observed": 1, "npc": 0}


def repair_main(argv=None):
    """CLI：python3 mud/aqi/memory/hygiene.py {audit|apply}"""
    argv = list(sys.argv[1:] if argv is None else argv)
    apply_ = "apply" in argv
    dry = not apply_
    out = {}
    out["retire"] = retire_kinds(dry_run=dry)
    out["places"] = resolve_place_contradictions("water", dry_run=dry)
    print(json.dumps({"dry_run": dry, **out}, ensure_ascii=False))
    return out


if __name__ == "__main__":
    if "audit" in sys.argv[1:]:
        print(json.dumps(audit(), ensure_ascii=False, indent=1))
    else:
        repair_main()
