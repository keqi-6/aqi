"""S2：fill/drink 只按显式游戏文本学习，未知不得误改水源。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-s2-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-s2-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
from aqi.core import store as S
from aqi.world import places
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-s2-db-"), "store.db")
from aqi.body import containers
from aqi.game.learning import learn_supply


def _seed():
    from aqi.world import places as _p
    _p.learn("water", "未明谷", source="confirmed", conf=1.0)
    _p.learn("water", "尚武堂", source="confirmed", conf=1.0)
    return {}, _p.load().get("water") or []


def _run(raw, cmds=("fill hulu",), water=(0, 0)):
    w, _ = _seed()
    st = {"location": "未明谷", "hp_num": {"water": water[0]}, "inventory": ["Hulu"]}
    bef = {"location": "未明谷", "hp_num": {"water": water[1]}, "inventory": ["Hulu"]}
    r = learn_supply(w, st, bef, list(cmds), raw)
    return w, r, places.load().get("water") or []


def test_fill_success_real_text_keeps_water():
    w, r, water = _run("你将葫芦装满清水。\n> ")
    assert r["filled"] is True
    assert w["water_here"] == "未明谷"
    assert "未明谷" in water
    assert not w.get("notices")


def test_fill_no_water_forgets():
    w, r, water = _run("这里没有地方可以装水。\n> ")
    assert r["filled"] is False
    assert w["water_here"] is None
    assert "未明谷" not in water, "fill 失败后规划视角不应再去这个点"
    # M11：事实不当场作废，只降级 fill_ok（亲见的水源仍在 entries 里）
    rows = [x for x in places.entries("water") if x["room"] == "未明谷"]
    assert rows and rows[0].get("fill_ok") is False, rows
    assert w.get("notices")


def test_fill_unknown_keeps_water():
    w, r, water = _run("你晃了晃葫芦。\n> ")
    assert r["filled"] is False
    assert w.get("water_here") is None  # 没成功，不写 here
    assert "未明谷" in water            # 但也不得 forget
    assert not w.get("notices")


def test_fill_missing_hulu_keeps_water():
    _, r, water = _run("你身上没有这样东西！\n> ")
    assert r["filled"] is False
    assert "未明谷" in water


def test_drink_unknown_does_not_mark_empty():
    called = []
    old = containers.mark_empty
    containers.mark_empty = lambda *a, **k: called.append(a)
    try:
        _run("你拿起葫芦咕噜噜地喝了几口清水。\n> ", cmds=("drink hulu",))
        assert called == []
    finally:
        containers.mark_empty = old


def test_drink_explicit_empty_marks_empty():
    called = []
    old = containers.mark_empty
    containers.mark_empty = lambda *a, **k: called.append(a)
    try:
        _run("葫芦是空的。\n> ", cmds=("drink hulu",))
        assert called
    finally:
        containers.mark_empty = old


if __name__ == "__main__":
    test_fill_success_real_text_keeps_water()
    test_fill_no_water_forgets()
    test_fill_unknown_keeps_water()
    test_fill_missing_hulu_keeps_water()
    test_drink_unknown_does_not_mark_empty()
    test_drink_explicit_empty_marks_empty()
    print("supply learning tests ok")
