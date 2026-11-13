"""探索层也必须读记忆层的地点（places），不能读已停写的 place_learned.json。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-ex-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-ex-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-ex-db-"), "store.db")
from aqi.world import places
from aqi.mind import explore


def test_known_places_reads_store():
    places.learn("water", "测试水点", source="confirmed", conf=1.0)
    assert "测试水点" in explore.known_places("water")


def test_search_needs_does_not_ask_when_place_known():
    places.learn("water", "测试水点2", source="confirmed", conf=1.0)
    st = {"location": "某处", "hp_num": {"water": 50, "food": 300}}
    out = explore.search_needs(st, {"drives": {}})
    assert "水" not in out, out


if __name__ == "__main__":
    test_known_places_reads_store()
    test_search_needs_does_not_ask_when_place_known()
    print("explore places tests ok")
