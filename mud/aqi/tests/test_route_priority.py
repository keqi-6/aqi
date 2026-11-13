"""P3-B1：observed 优先于 localmap，但不删 localmap。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import route
from aqi.world import map as wmap


def test_observed_beats_localmap():
    m = {"rooms": {}, "edges": {
        "A|south": "B", "B|east": "C", "C|south": "D",
        "A|north": "X", "X|south": "D"},
         "blocked": {}, "edge_meta": {
             "A|south": {"source": "observed"}, "B|east": {"source": "observed"},
             "C|south": {"source": "observed"},
             "A|north": {"source": "localmaps"}, "X|south": {"source": "localmaps"}}}
    old = wmap.load
    wmap.load = lambda: m
    try:
        assert route.path("A", "D") == ["south", "east", "south"]
    finally:
        wmap.load = old


def test_localmap_only_still_works():
    m = {"rooms": {}, "edges": {"A|north": "X", "X|south": "D"},
         "blocked": {}, "edge_meta": {
             "A|north": {"source": "localmaps"}, "X|south": {"source": "localmaps"}}}
    old = wmap.load
    wmap.load = lambda: m
    try:
        assert route.path("A", "D") == ["north", "south"]
    finally:
        wmap.load = old


if __name__ == "__main__":
    test_observed_beats_localmap(); test_localmap_only_still_works()
    print("route priority tests ok")
