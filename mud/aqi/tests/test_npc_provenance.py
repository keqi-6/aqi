"""P3-B2a：NPC 目的地必须有近期 observed provenance。"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import navigation
from aqi.world import map as wmap


def _map():
    return {"rooms": {"A": {"npcs": ["You kunyi"]},
                      "B": {"npcs": ["You kunyi"]}},
            "edges": {"A|east": "B"}, "blocked": {}, "edge_meta": {
                "A|east": {"source": "observed"}}}


def test_fresh_npc_only():
    old = wmap.load
    wmap.load = lambda: _map()
    try:
        assert navigation.find_npc("You kunyi", "A", world={}, fresh_only=True) is None
        w = {"npc_seen": {"you kunyi": {"room": "B", "ts": time.time(), "source": "observed"}}}
        f = navigation.find_npc("You kunyi", "A", world=w, fresh_only=True)
        assert f and f["room"] == "B", f
        w["npc_seen"]["you kunyi"]["ts"] = time.time() - 7200
        assert navigation.find_npc("You kunyi", "A", world=w, fresh_only=True) is None
    finally:
        wmap.load = old


if __name__ == "__main__":
    test_fresh_npc_only()
    print("npc provenance tests ok")
