"""T8b：inner/automations 不得把 private 事件当成群聊。"""
import os, sys, tempfile, types
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-t8b-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-t8b-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import inner, automations


def _fake_bus(rows):
    m = types.ModuleType("bus")
    m.recent = lambda seconds, source: rows
    m.push = lambda *a, **k: None
    return m


def test_inner_ignores_private():
    old = sys.modules.get("bus")
    sys.modules["bus"] = _fake_bus([{"kind": "in", "visibility": "private",
                                     "text": "SECRET_PRIVATE_TEXT", "ts": 1}])
    try:
        d = inner.tick({"location": "A", "hp_num": {"water": 100, "max_water": 100}},
                       {"quest": {"has_task": True}})
        assert all("SECRET_PRIVATE_TEXT" not in t["text"] for t in d.get("thoughts", [])), d
    finally:
        if old is not None: sys.modules["bus"] = old
        else: sys.modules.pop("bus", None)


def test_automations_ignores_private():
    old = sys.modules.get("bus")
    sys.modules["bus"] = _fake_bus([{"kind": "in", "visibility": "private",
                                     "text": "SECRET_PRIVATE_TEXT", "ts": 1}])
    try:
        notes = automations.check({}, {}, now=10**9)
        assert "群里安静快一小时了，没什么人说话" not in notes, notes
    finally:
        if old is not None: sys.modules["bus"] = old
        else: sys.modules.pop("bus", None)


if __name__ == "__main__":
    test_inner_ignores_private()
    test_automations_ignores_private()
    print("inner/automation visibility tests ok")
