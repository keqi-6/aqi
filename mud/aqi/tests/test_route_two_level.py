"""M17/R4：verified 规划 + 最多一次 candidate 探路 + 走过升级。

来源：10-30 12:28 已批准 R1→R3→R2→R4；M14 只 mark candidate，route 仍可
连续穿猜测边。现场：当铺 verified-only 只剩 1 个可达房间，因为
当铺|east 仍是 candidate；13:45 实际从山庄大门 west 走进当铺。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import route
from aqi.world import map as wmap


def _run(m, fn):
    old = wmap.load
    wmap.load = lambda: m
    try:
        return fn()
    finally:
        wmap.load = old


def test_one_candidate_probe_allowed():
    m = {"rooms": {}, "edges": {"A|south": "B", "B|east": "C"},
         "blocked": {}, "edge_meta": {
             "A|south": {"source": "localmaps", "candidate": True},
             "B|east": {"source": "observed"}}}
    assert _run(m, lambda: route.path("A", "C")) == ["south", "east"]


def test_two_candidates_cannot_be_chained():
    m = {"rooms": {}, "edges": {
        "A|south": "B", "B|east": "C", "C|south": "D"},
         "blocked": {}, "edge_meta": {
             "A|south": {"source": "localmaps", "candidate": True},
             "B|east": {"source": "llm", "candidate": True},
             "C|south": {"source": "observed"}}}
    assert _run(m, lambda: route.path("A", "D")) == []


def test_reverse_move_upgrades_candidate():
    m = {"rooms": {"当铺": {"exits": ["east"]}},
         "edges": {"当铺|east": "山庄大门"}, "blocked": {},
         "edge_meta": {"当铺|east": {"source": "localmaps", "conf": 0.55,
                                      "candidate": True}}}
    wmap.record_move(m, "山庄大门", "west", "当铺", True)
    meta = m["edge_meta"]["当铺|east"]
    assert meta.get("candidate") is False, meta
    assert meta.get("source") == "reverse", meta


def test_candidate_is_usable_as_one_probe():
    m = {"rooms": {}, "edges": {"当铺|east": "山庄大门"}, "blocked": {},
         "edge_meta": {"当铺|east": {"source": "localmaps", "candidate": True}}}
    assert _run(m, lambda: route.path("当铺", "山庄大门")) == ["east"]


if __name__ == "__main__":
    test_one_candidate_probe_allowed()
    test_two_candidates_cannot_be_chained()
    test_reverse_move_upgrades_candidate()
    test_candidate_is_usable_as_one_probe()
    print("route two-level tests ok")
