"""P1.4：事实必须带最近成功时间；旧值不能冒充现在。"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body import state


def test_stamp_per_field():
    st = state.stamp({"observed_at": 100.0, "look_at": 90.0}, 200.0,
                     look_ok=True, body_at=150.0, body_fresh=False, inv_ok=True)
    assert st["look_at"] == 200.0
    assert st["inventory_at"] == 200.0
    assert st["body_at"] == 150.0
    assert st["observed_at"] == 200.0
    assert st["last_attempt_at"] == 200.0


def test_stamp_failure_keeps_observed_at():
    st = state.stamp({"observed_at": 100.0, "look_at": 90.0}, 300.0)
    assert st["observed_at"] == 100.0
    assert st["look_at"] == 90.0
    assert st["last_attempt_at"] == 300.0


def test_snapshot_stamps_body_and_scene():
    import os as _os
    from aqi.body import parse
    from aqi.body.body import Body
    old = _os.environ.get("AQI_MUD_CLI")
    _os.environ["AQI_MUD_CLI"] = "0"
    try:
        b = Body()
        look_raw = "尚武堂 - \n这里明显的出口有 south 和 north。\n> "
        hp_raw = "│【食物】 39 / 300 [饥饿] │【饮水】 0 / 300 [饥渴] │"
        inv_raw = "│野果(Ye guo)×2  葫芦(Hulu)×1 │"
        b.look = lambda: (look_raw, parse.look(look_raw))
        b.hp = lambda: (hp_raw, parse.hp(hp_raw))
        b.inventory = lambda: (inv_raw, parse.inventory(inv_raw))
        st = b.snapshot(full=True)
        assert st.get("look_at", 0) > 0
        assert st.get("body_at", 0) > 0
        assert st.get("inventory_at", 0) > 0
        assert st.get("observed_at", 0) > 0
        assert st["last_attempt_at"] == st["observed_at"]
    finally:
        if old is None:
            _os.environ.pop("AQI_MUD_CLI", None)
        else:
            _os.environ["AQI_MUD_CLI"] = old


if __name__ == "__main__":
    test_stamp_per_field()
    test_stamp_failure_keeps_observed_at()
    test_snapshot_stamps_body_and_scene()
    print("freshness stamp tests ok")
