"""路线使用 localmap guidance；blocked/stale 才不可用。"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import route
from aqi.world import map as wmap


def test_localmap_guidance_usable_and_blocked():
    m = {"rooms": {}, "edges": {"A|south": "B", "B|east": "C"},
         "blocked": {}, "edge_meta": {
             "A|south": {"source": "localmaps", "conf": 0.55},
             "B|east": {"source": "localmaps", "conf": 0.55}}}
    old = wmap.load
    wmap.load = lambda: m
    try:
        assert route.path("A", "C") == ["south", "east"]
        m["blocked"]["B|east"] = "x"
        assert route.path("A", "C") == []
        m["blocked"].clear()
        m["edge_meta"]["B|east"]["stale"] = True
        assert route.path("A", "C") == []
    finally:
        wmap.load = old


def test_sync_exits_unblocks_and_blocks():
    m = {"rooms": {"A": {"exits": ["south"]}}, "edges": {"A|south": "B"},
         "blocked": {}, "edge_meta": {"A|south": {"source": "localmaps", "conf": 0.55}}}
    wmap.sync_exits(m, "A", ["north"])
    assert "A|south" in m["blocked"]
    wmap.sync_exits(m, "A", ["north", "south"])
    assert "A|south" not in m["blocked"]
    assert m["edge_meta"]["A|south"].get("stale") is False


if __name__ == "__main__":
    test_localmap_guidance_usable_and_blocked(); test_sync_exits_unblocks_and_blocks()
    print("route guidance tests ok")
