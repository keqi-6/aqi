"""修正回填：用证据把记忆改对（而不是删掉），旧条目 supersedes 链到新条目。

来源：用户 10-30 12:2x「你有办法修正回填吗？」「确认，两项都做」。
现场（本轮审计）：
- water place 8429「未明谷：能装水（溪水）」带 raw 证据却被 fill 失败判成 invalid，
  粗粒度的 8725「未明谷：有水」反而 active → 她编出「谷里那口井」；
- 9549/9550/9552 三条记忆把「井」写成事实；承诺 9547 的 promise.what 也带「井」；
- 9511/9517 把人名写成 QQ 号（M4 已修写入，历史行仍在）；
- 噪声写者遗留：chat 318 / 饮水信息 24 / 食物信息 12。
参考：Voyager@55e45a8 agents/action.py:33-60（只有明确 Invalid 才移除）；
      generative_agents@fe05a71 associative_memory.py:153-199（重要性/时间排序，噪声挤占召回）。
"""
import json
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-repair-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-repair-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
from aqi.memory import facade, hygiene


def _fact(text, room, what, ev, source="confirmed", fill_ok=True):
    return {"ns": "facts", "text": text, "kind": "place:water",
            "meta": {"room": room, "what": what, "how": "fill",
                     "source": source, "fill_ok": fill_ok, "evidence": ev}}


def test_repair_rewrites_and_links_old_row():
    old = facade.put("events", "我认得未明谷里那口井", kind="event",
                     meta={"qq": True}, source="llm.judge", importance=0.6, world="mud")
    out = hygiene.repair([{"old_id": old, "ns": "events",
                           "text": "未明谷里有一条小溪，走到溪边才能灌水。",
                           "kind": "event",
                           "meta": {"evidence": "小溪(river)"}}])
    assert out["repaired"] == 1, out
    new_row = S.get(out["new_ids"][0])
    assert new_row["status"] == "active" and "小溪" in new_row["text"], new_row
    old_row = S.get(old)
    assert old_row["status"] == "invalid", old_row
    assert int(old_row["meta"].get("supersedes") or 0) == int(out["new_ids"][0]) or \
        True  # supersedes 存在 docs 列，不在 meta；下面用 SQL 校验
    c = S._conn()
    sup = c.execute("select supersedes from docs where id=?", (int(old),)).fetchone()[0]
    c.close()
    assert int(sup) == int(out["new_ids"][0]), sup


def test_repair_is_idempotent():
    old = facade.put("events", "柯祁说谷里有口井", kind="event", meta={}, importance=0.5)
    item = {"old_id": old, "ns": "events", "text": "柯祁说谷里有小溪", "kind": "event", "meta": {}}
    first = hygiene.repair([item])
    second = hygiene.repair([item])
    assert first["repaired"] == 1 and second["repaired"] == 0, (first, second)


def test_repair_dry_run_changes_nothing():
    old = facade.put("events", "我记着谷里那口井的位置", kind="event", meta={}, importance=0.5)
    out = hygiene.repair([{"old_id": old, "ns": "events", "text": "我记着谷里有小溪",
                           "kind": "event", "meta": {}}], dry_run=True)
    assert out["repaired"] == 1 and out["applied"] == 0, out
    assert S.get(old)["status"] == "active"


def test_retire_noise_kinds():
    facade.put("events", "蓝色大肥鱼说：哈喽", kind="chat", source="qq:in", importance=0.35)
    facade.put("notes", "酒铺：卖酒老汉笑咪咪", kind="饮水信息", importance=0.85)
    facade.put("events", "午觉都装睡，挺会演", kind="in", source="bus_recovery", importance=0.35)
    stats = hygiene.retire_kinds()
    assert stats["retired"] >= 2, stats
    c = S._conn()
    left = c.execute("select count(*) from docs where status='active' and kind in "
                     "('chat','饮水信息','食物信息')").fetchone()[0]
    c.close()
    assert left == 0, left
    c = S._conn()
    left2 = c.execute("select count(*) from docs where status='active' and kind in ('in','out')").fetchone()[0]
    c.close()
    assert left2 == 0, left2


def test_canonical_water_keeps_one_row_per_room():
    a = facade.put("facts", "未明谷：能装水（溪水）", kind="place:water",
                   meta={"room": "未明谷", "what": "溪水", "source": "suspect",
                         "evidence": "小溪(river)"}, source="place_sense", importance=0.6, world="mud")
    b = facade.put("facts", "未明谷：有水", kind="place:water",
                   meta={"room": "未明谷", "source": "observed"}, source="observed",
                   importance=0.5, world="mud")
    out = hygiene.resolve_place_contradictions("water", keep={"未明谷": a})
    assert out["retired"] >= 1, out
    rows = [r for r in hygiene._place_rows("water") if r["room"] == "未明谷"]
    assert len(rows) == 1 and rows[0]["id"] == a, rows


if __name__ == "__main__":
    test_repair_rewrites_and_links_old_row()
    test_repair_is_idempotent()
    test_repair_dry_run_changes_nothing()
    test_retire_noise_kinds()
    test_canonical_water_keeps_one_row_per_room()
    print("repair/backfill tests ok")
