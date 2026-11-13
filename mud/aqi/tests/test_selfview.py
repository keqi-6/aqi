"""MEM8：SelfView 单读模型；身体/承诺带年龄，MUD 不读私聊。"""
import os, sys, time, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-selfview-"))
from aqi.mind import selfstate
from aqi.social import commitments, people, qq_mind


def _view(surface="qq", group="G"):
    now = time.time()
    state = {"location": "正厅", "hp_num": {"water": 10, "food": 20},
             "hp_at": now - 1200, "look_at": now}
    world = {"last_state": state}
    return selfstate.build_view(world, state, group=group, surface=surface, now=now)


def test_body_age_and_stale():
    v = _view()
    assert v["body"]["water"] == 10
    assert v["body"]["body_age_min"] >= 19
    assert v["body"]["stale"] is True
    assert v["body"]["scene_age_min"] == 0


def test_commitment_has_age():
    old = commitments.open_items
    commitments.open_items = lambda: [{"what": "买剑", "ts": time.time() - 3600}]
    try:
        v = _view()
        assert v["commitments"] and v["commitments"][0]["what"] == "买剑"
        assert v["commitments"][0]["age_min"] >= 59
    finally:
        commitments.open_items = old


def test_mud_surface_does_not_read_qq():
    old = qq_mind.summary
    qq_mind.summary = lambda g: (_ for _ in ()).throw(AssertionError("mud 不应读 QQ"))
    try:
        v = _view(surface="mud", group="")
        assert not (v.get("social") or {}).get("summary")
    finally:
        qq_mind.summary = old


def test_group_profile_keeps_group_summary():
    old = qq_mind.summary
    qq_mind.summary = lambda g: "群话题" if g == "G" else "错桶"
    try:
        v = _view(surface="qq:group", group="G")
        assert v["social"]["private"] is False
        assert v["social"]["group"] == "G"
        assert v["social"]["summary"] == "群话题"
    finally:
        qq_mind.summary = old


def test_tick_uses_group_and_private_profiles():
    now = time.time()
    st = {"location": "正厅", "hp_num": {"water": 1, "food": 2}, "hp_at": now, "look_at": now}
    world = {"last_state": st}
    old = qq_mind.summary
    qq_mind.summary = lambda g: "私聊话题" if str(g).startswith("private:") else "群话题"
    try:
        g = selfstate.tick(world, st, group="G")
        p = selfstate.tick(world, st, group="private:1")
        assert g["view"]["surface"] == "qq:group", g["view"].get("surface")
        assert p["view"]["surface"] == "qq:private", p["view"].get("surface")
        assert p["view"]["social"]["private"] is True
        assert p["view"]["social"]["summary"] == "私聊话题"
    finally:
        qq_mind.summary = old


def test_private_surface_can_read_private_bucket():
    old = qq_mind.summary
    qq_mind.summary = lambda g: "私聊话题" if str(g).startswith("private:") else "群话题"
    try:
        v = _view(surface="qq:private", group="private:1")
        assert v["social"]["private"] is True
        assert v["social"]["summary"] == "私聊话题"
    finally:
        qq_mind.summary = old


if __name__ == "__main__":
    test_body_age_and_stale()
    test_commitment_has_age()
    test_mud_surface_does_not_read_qq()
    test_group_profile_keeps_group_summary()
    test_tick_uses_group_and_private_profiles()
    test_private_surface_can_read_private_bucket()
    print("selfview tests ok")
