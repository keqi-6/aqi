"""动态出口由 exits 观察驱动，不写死 15 秒/命令。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import map as wmap
from aqi.mind import route


def test_gate_exit_observation():
    m = {"rooms": {"长廊": {"exits": ["north"]}},
         "edges": {"长廊|south": "山庄大门"}, "blocked": {}, "edge_meta": {}}
    old = wmap.load
    wmap.load = lambda: m
    try:
        wmap.sync_exits(m, "长廊", ["north"])
        assert route.path("长廊", "山庄大门") == []
        wmap.sync_exits(m, "长廊", ["north", "south"])
        assert route.path("长廊", "山庄大门") == ["south"]
        wmap.sync_exits(m, "长廊", ["north"])
        assert route.path("长廊", "山庄大门") == []
    finally:
        wmap.load = old


if __name__ == "__main__":
    test_gate_exit_observation()
    print("gate observation tests ok")
