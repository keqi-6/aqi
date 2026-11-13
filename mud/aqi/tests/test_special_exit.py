"""P3-C0：特殊出口必须按实际命令记录/执行，不能被普通 exits 清掉。"""
import os, sys, tempfile, time
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-p3c0-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-p3c0d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import map as wm
from aqi.game import learning, reflexes


def _m():
    return {"rooms": {"A": {"exits": ["east"]}, "B": {"exits": []}},
            "edges": {"A|north": "B", "A|climb path": "B"},
            "blocked": {}, "edge_meta": {}}


def test_sync_exits_does_not_block_special():
    m = wm.sync_exits(_m(), "A", ["east"])
    assert "A|north" in m["blocked"]
    assert "A|climb path" not in m["blocked"]


def test_learn_move_records_full_special_command():
    m = _m()
    old_load, old_save = wm.load, wm.save
    wm.load, wm.save = lambda: m, lambda x: None
    try:
        world = {}
        learning.learn_move(world, {"location": "A"}, {"location": "B"}, ["climb path"])
        assert m["edges"].get("A|climb path") == "B"
        assert "A|down" not in m["edges"]
        assert world["last_dir"] == "climb path"
    finally:
        wm.load, wm.save = old_load, old_save


def test_reflex_plan_accepts_special_edge():
    m = _m()
    old_load = wm.load
    wm.load = lambda: m
    sent = []
    try:
        world = {"plan": {"steps": ["climb path"], "i": 0,
                          "goal": "去镇上", "ts": time.time(), "source": "mind"}}
        st = {"location": "A", "exits": ["east"], "hp_num": {"water": 100, "food": 100}}
        r = reflexes.plan(st, world, lambda c: sent.append(c) or "你轻轻松松地爬了上来。\n> ",
                          lambda full=True: ({"location": "B", "exits": []}, ""))
        assert r is not None and sent == ["climb path"], (r, sent)
    finally:
        wm.load = old_load


if __name__ == "__main__":
    test_sync_exits_does_not_block_special()
    test_learn_move_records_full_special_command()
    test_reflex_plan_accepts_special_edge()
    print("special exit tests ok")
