"""P3-C2：走过的边补反向，不覆盖已有观测。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import map as M


def test_record_move_adds_reverse():
    m = {"rooms": {}, "edges": {}, "blocked": {}, "edge_meta": {}}
    M.record_move(m, "A", "east", "B", True)
    assert m["edges"]["A|east"] == "B"
    assert m["edges"]["B|west"] == "A"
    assert m["edge_meta"]["B|west"]["source"] == "reverse"


def test_reverse_does_not_overwrite_existing():
    m = {"rooms": {}, "edges": {"B|west": "C"}, "blocked": {}, "edge_meta": {}}
    M.record_move(m, "A", "east", "B", True)
    assert m["edges"]["B|west"] == "C"


if __name__ == "__main__":
    test_record_move_adds_reverse()
    test_reverse_does_not_overwrite_existing()
    print("map reverse tests ok")
