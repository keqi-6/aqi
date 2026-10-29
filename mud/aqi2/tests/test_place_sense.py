"""地点属性必须由 LLM 感知判断，程序只存结论+证据。

真实现场（2026-10-29）：`navigation.TAGS` 用房间名字里的“溪/河/桥/谷”判水源，
`places.known()` 取列表末项，于是药铺/酒铺被当成水源，她渴着在镇上打转。
规则（AGENTS.md）：规则只处理格式/生命周期，含义交给语义层（LLM + 结构化输出）。
"""
import os, sys, tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-place-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-place-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.mind import place_sense, understand, navigation
from aqi.world import places


def _res(**kw):
    base = {k: {"known": False, "confidence": 0.0, "evidence": ""}
            for k in ("water", "food", "sleep", "shop")}
    base.update(kw)
    return base


def _fake(result, calls):
    def fake(kind, raw, state=None, world=None, timeout=15):
        calls.append(kind)
        return result
    return fake


def test_llm_water_true_writes_place_with_evidence():
    calls = []
    old = understand.parse
    understand.parse = _fake(_res(water={"known": True, "confidence": 0.8,
                                         "evidence": "溪水叮咚", "how": "fill",
                                         "what": "溪水", "needs_money": False}), calls)
    try:
        world = {}
        place_sense.sense(world, {"location": "测试谷",
                                  "raw": "山谷绿树成荫，耳边听到溪水叮咚，不远处有一条小溪。"}, "")
        assert "测试谷" in (places.load().get("water") or []), places.load().get("water")
        meta = places.info("water", "测试谷")
        assert meta.get("source") == "suspect" and meta.get("evidence")
        assert meta.get("how") == "fill" and meta.get("needs_money") is False
        assert calls == ["place"], calls
    finally:
        understand.parse = old


def test_llm_unknown_not_written():
    calls = []
    old = understand.parse
    understand.parse = _fake(_res(), calls)
    try:
        world = {}
        place_sense.sense(world, {"location": "测试空房",
                                  "raw": "这是一间空荡荡的屋子，什么也没有。"}, "")
        assert "测试空房" not in (places.load().get("water") or [])
    finally:
        understand.parse = old


def test_same_room_and_raw_not_perceived_twice():
    calls = []
    old = understand.parse
    understand.parse = _fake(_res(water={"known": True, "confidence": 0.7,
                                         "evidence": "井"}), calls)
    try:
        world = {}
        st = {"location": "测试井边", "raw": "院子里有一口老井，井水清亮，旁边放着几个木桶，打水很方便。"}
        place_sense.sense(world, st, "")
        place_sense.sense(world, st, "")
        assert calls == ["place"], calls
    finally:
        understand.parse = old


def test_quote_must_appear_in_raw():
    calls = []
    old = understand.parse
    understand.parse = _fake(_res(water={"known": True, "confidence": 0.9,
                                         "evidence": "后院有一口水井"}), calls)
    try:
        world = {}
        place_sense.sense(world, {"location": "测试戊",
                                  "raw": "一间空屋子，桌上落满灰，没有别的。"}, "")
        assert "测试戊" not in (places.load().get("water") or [])
    finally:
        understand.parse = old


def test_denied_room_not_rewritten_by_llm():
    places.mark_denied("water", "测试己", "fill: 这里没有地方可以装水")
    calls = []
    old = understand.parse
    understand.parse = _fake(_res(water={"known": True, "confidence": 0.95,
                                         "evidence": "溪水叮咚"}), calls)
    try:
        world = {}
        place_sense.sense(world, {"location": "测试己",
                                  "raw": "山谷里溪水叮咚，岸边散落一些物什。"}, "")
        assert "测试己" not in (places.load().get("water") or [])
    finally:
        understand.parse = old


def test_confirmed_beats_llm_in_known():
    places.learn("water", "测试甲", source="llm", conf=0.9)
    places.learn("water", "测试乙", source="confirmed", conf=0.9)
    assert places.known("water") == "测试乙"


def test_navigation_ignores_name_only_rooms():
    from aqi.mind import route
    old = route.steps
    route.steps = lambda a, b: [("north", b)]
    try:
        map_data = {"rooms": {"小溪边": {}, "测试丙": {}}}
        places.learn("water", "测试丙", source="confirmed", conf=1.0)
        opts = navigation.places("water", "起点", map_data)
        assert [o["room"] for o in opts] == ["测试丙"], opts
    finally:
        route.steps = old


if __name__ == "__main__":
    test_llm_water_true_writes_place_with_evidence()
    test_llm_unknown_not_written()
    test_same_room_and_raw_not_perceived_twice()
    test_quote_must_appear_in_raw()
    test_denied_room_not_rewritten_by_llm()
    test_confirmed_beats_llm_in_known()
    test_navigation_ignores_name_only_rooms()
    print("place sense tests ok")
