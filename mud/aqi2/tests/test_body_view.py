"""P4-B：BodyView 是唯一新鲜度真相；旧场景不能被当现在。"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import selfstate


def _state(now, look_age=10, hp_age=10, loc="铁匠铺", look_ok=True):
    return {"location": loc, "look_at": now - look_age, "hp_at": now - hp_age,
            "look_ok": look_ok, "hp_num": {"water": 30, "food": 100}}


def test_fresh_body_view():
    now = 1_000_000.0
    v = selfstate.body_view(state=_state(now), now=now)
    assert v["available"] is True and v["fresh"] is True, v
    assert v["source"] == "observed"
    assert v["location"] == "铁匠铺"
    assert v["look_age_s"] == 10 and v["hp_age_s"] == 10


def test_stale_scene_is_not_current():
    now = 1_000_000.0
    v = selfstate.body_view(state=_state(now, look_age=300), now=now)
    assert v["available"] is False and v["fresh"] is False, v
    assert v["source"] == "stale"
    assert v["location"] == "铁匠铺"  # 仍可“最后看到”，但不能说现在
    assert v["look_age_s"] == 300


def test_old_hp_is_stale_even_if_scene_fresh():
    now = 1_000_000.0
    v = selfstate.body_view(state=_state(now, hp_age=900), now=now)
    assert v["available"] is True and v["fresh"] is False, v
    assert v["source"] == "stale"


def test_missing_location_is_unavailable():
    now = 1_000_000.0
    v = selfstate.body_view(state={"look_at": now - 10}, now=now)
    assert v["available"] is False and v["fresh"] is False
    assert v["source"] == "unavailable"
    assert v["location"] == ""


def test_look_ok_false_is_unavailable():
    now = 1_000_000.0
    v = selfstate.body_view(state=_state(now, look_ok=False), now=now)
    assert v["available"] is False and v["fresh"] is False, v


def test_build_view_exposes_same_freshness():
    now = 1_000_000.0
    v = selfstate.build_view(world={"last_state": _state(now, look_age=300)}, now=now)
    assert v["body"]["available"] is False
    assert v["body"]["fresh"] is False
    assert v["body"]["source"] == "stale"


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("body view tests ok")
