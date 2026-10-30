"""R4：地图边只收「有方向、有目标」的事实；空方向边不再永久残留。

来源：用户 12:2x「确定，去修吧」。现场：map.json 78 条边里 30 条 blocked（38%）、
32 条是 llm/localmaps 猜的（41%）；两条空方向边 `未明谷|`、`集镇小道|`
（source=observed, conf=1.0）——`record_move` 不校验 direction 为空，
`sync_exits` 只遍历 DIR_ALIAS 内的普通方向，所以空方向键永远不被校正。
参考：Voyager@55e45a8 agents/action.py:33-60（位置知识只做局部失效，不写没证据的边）。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r4-rt-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r4-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import map as wmap


def _m():
    return {"rooms": {"A": {"exits": ["north"]}, "B": {"exits": ["south"]}},
            "edges": {"A|north": "B"},
            "blocked": {}, "edge_meta": {"A|north": {"source": "observed", "conf": 1.0}}}


def test_record_move_refuses_empty_direction():
    m = _m()
    wmap.record_move(m, "A", "", "B", True)
    wmap.record_move(m, "A", "   ", "B", True)
    assert "A|" not in m["edges"], m["edges"]
    assert "A|   " not in m["edges"], m["edges"]


def test_sync_exits_blocks_empty_direction_edge():
    m = _m()
    m["edges"]["A|"] = "C"
    m["edge_meta"]["A|"] = {"source": "observed", "conf": 1.0}
    m = wmap.sync_exits(m, "A", ["north"])
    assert "A|" in (m.get("blocked") or {}), m.get("blocked")
    assert (m["edge_meta"].get("A|") or {}).get("stale") is True


def test_prune_bad_edges_removes_empty_and_targetless():
    m = _m()
    m["edges"]["A|"] = "C"
    m["edges"]["A|east"] = ""
    m["edge_meta"]["A|"] = {"source": "observed"}
    n = wmap.prune_bad_edges(m)
    assert n == 2, n
    assert request_keys(m) == {"A|north"}, m["edges"]


def request_keys(m):
    return set(m["edges"])


def test_guess_edges_are_marked_candidate():
    m = _m()
    wmap.record_move(m, "A", "east", "C", True)
    m["edges"]["B|south"] = "A"
    m["edge_meta"]["B|south"] = {"source": "localmaps", "conf": 0.55}
    wmap.mark_candidates(m)
    assert (m["edge_meta"]["B|south"] or {}).get("candidate") is True
    assert not (m["edge_meta"]["A|north"] or {}).get("candidate")


if __name__ == "__main__":
    test_record_move_refuses_empty_direction()
    test_sync_exits_blocks_empty_direction_edge()
    test_prune_bad_edges_removes_empty_and_targetless()
    test_guess_edges_are_marked_candidate()
    print("map edge hygiene tests ok")
