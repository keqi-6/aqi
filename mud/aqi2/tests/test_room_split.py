"""Batch A1.3b：同名房节点拆分迁移（纯函数，不写磁盘）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world.map import split_room_identity


def _m():
    return {
        "rooms": {
            "集镇小道": {"first": "10-27 13:11", "visits": 306,
                       "desc": "old", "items": ["x"], "npcs": ["Qissestrx"],
                       "shop": [{"name": "钢剑"}], "exits": ["north"]},
            "铁匠铺": {"first": "", "visits": 1, "desc": "", "items": [], "npcs": [], "exits": ["east"]},
            "酒铺": {"first": "", "visits": 1, "desc": "", "items": [], "npcs": [], "exits": ["northwest"]},
        },
        "edges": {
            "集镇小道|west": "铁匠铺",
            "集镇小道|east": "杂货铺",
            "集镇小道|southeast": "酒铺",
            "铁匠铺|east": "集镇小道",
            "酒铺|northwest": "集镇小道",
        },
        "edge_meta": {
            "集镇小道|west": {"source": "observed", "conf": 1.0},
            "铁匠铺|east": {"source": "observed", "conf": 1.0},
            "酒铺|northwest": {"source": "observed", "conf": 1.0},
        },
        "blocked": {"集镇小道|east": "10-30 12:00"},
    }


def _parts():
    return [
        {"key": "集镇小道1", "name": "集镇小道", "desc": "A", "exits": ["north", "east", "south", "west"],
         "edges": {"west": {"to": "铁匠铺", "meta": {"source": "observed", "conf": 1.0}},
                   "east": {"to": "杂货铺", "meta": {"source": "localmaps", "conf": 0.55}},
                   "south": {"to": "缓坡", "meta": {"source": "localmaps", "conf": 0.55}}}},
        {"key": "集镇小道2", "name": "集镇小道", "desc": "B", "exits": ["south", "north", "northeast", "southeast", "west"],
         "edges": {"southeast": {"to": "酒铺", "meta": {"source": "observed", "conf": 1.0}},
                   "west": {"to": "杏子林", "meta": {"source": "localmaps", "conf": 0.55}}}},
    ]


def test_split_removes_old_room_and_its_stale_data():
    m, rep = split_room_identity(_m(), "集镇小道", _parts())
    assert "集镇小道" not in m["rooms"]
    assert "集镇小道1" in m["rooms"] and "集镇小道2" in m["rooms"]
    for k in ("集镇小道1", "集镇小道2"):
        assert m["rooms"][k]["name"] == "集镇小道"
        assert m["rooms"][k]["shop"] == []
        assert m["rooms"][k]["npcs"] == []
        assert m["rooms"][k]["visits"] == 0
    assert rep["ok"] is True and rep["new"] == ["集镇小道1", "集镇小道2"], rep


def test_split_edges_and_blocks_are_rekeyed():
    m, _ = split_room_identity(_m(), "集镇小道", _parts())
    assert "集镇小道|west" not in m["edges"]
    assert "集镇小道|east" not in m["blocked"]
    assert m["edges"]["集镇小道1|west"] == "铁匠铺"
    assert m["edges"]["集镇小道2|southeast"] == "酒铺"
    assert m["edges"]["铁匠铺|east"] == "集镇小道1"
    assert m["edges"]["酒铺|northwest"] == "集镇小道2"


def test_orphan_edges_pointing_to_old_room_are_removed():
    m = _m()
    m["edges"]["药铺|south"] = "集镇小道"
    m["edge_meta"]["药铺|south"] = {"source": "observed", "conf": 1.0}
    new, rep = split_room_identity(m, "集镇小道", _parts())
    assert "药铺|south" not in new["edges"]
    assert "药铺|south" not in new["edge_meta"]
    assert "药铺|south" in rep["removed_orphans"], rep


def test_split_keeps_observed_meta_and_marks_ambiguous_reverse():
    m, _ = split_room_identity(_m(), "集镇小道", _parts())
    assert m["edge_meta"]["集镇小道1|west"]["source"] == "observed"
    # 两个 part 若指向同一反向边，标 candidate/ambiguous，不静默选一个
    assert m["edge_meta"]["铁匠铺|east"].get("ambiguous_rooms") is None
    base = _m()
    base["edges"]["缓坡|north"] = "集镇小道"
    m2, _ = split_room_identity(base, "集镇小道", [
        {"key": "集镇小道1", "name": "集镇小道", "edges": {"south": "缓坡"}},
        {"key": "集镇小道2", "name": "集镇小道", "edges": {"south": "缓坡"}},
    ])
    assert m2["edge_meta"]["缓坡|north"].get("candidate") is True
    assert m2["edge_meta"]["缓坡|north"].get("ambiguous_rooms") == ["集镇小道1", "集镇小道2"]


if __name__ == "__main__":
    test_split_removes_old_room_and_its_stale_data()
    test_split_edges_and_blocks_are_rekeyed()
    test_orphan_edges_pointing_to_old_room_are_removed()
    test_split_keeps_observed_meta_and_marks_ambiguous_reverse()
    print("room split tests ok")
