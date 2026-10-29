"""P3-6a：水/食物路线只用已知地点；不自动生成 intention。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-test-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-test-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import refresh
from aqi.mind import route, navigation, intentions
from aqi.world import places


def test_route_for_need_known_or_unknown():
    old_p, old_d, old_n = places.known, route.describe_steps, navigation.places
    try:
        places.known = lambda kind: "已知水源"
        route.describe_steps = lambda a, b: "往南到" + b
        assert refresh._route_for_need({"location": "A"}, {"aims": [{"id": "water"}]}) == "往南到已知水源"
        places.known = lambda kind: ""
        navigation.places = lambda kind, start: []
        assert refresh._route_for_need({"location": "A"}, {"aims": [{"id": "water"}]}) == ""
    finally:
        places.known, route.describe_steps, navigation.places = old_p, old_d, old_n


def test_context_does_not_auto_intend():
    old_adv = navigation.advise
    old_i = intentions.all
    try:
        navigation.advise = lambda st, w: {"need": "water", "unknown": False, "options": [
            {"room": "已知水源", "first": "south", "route": "往南"}]}
        before = [i for i in intentions.all() if i.get("status") == "active"]
        w = {"aims": [{"id": "water"}], "frontier": [], "drives": {"口渴": 1.0}}
        st = {"location": "A", "exits": ["south"], "hp_num": {"water": 0, "food": 0},
              "npcs": [], "inventory": [], "room_items": []}
        refresh.context(st, w)
        after = [i for i in intentions.all() if i.get("status") == "active"]
        assert len(after) <= len(before), (before, after)
        # 架构收敛：nav 只留在 world.nav，不再往 opportunities 塞第二份
        assert (w.get("nav") or {}).get("options"), w.get("nav")
        assert not any(x.get("kind") == "nav" for x in (w.get("opportunities") or [])), w.get("opportunities")
    finally:
        navigation.advise = old_adv


if __name__ == "__main__":
    test_route_for_need_known_or_unknown(); test_context_does_not_auto_intend()
    print("survival route tests ok")
