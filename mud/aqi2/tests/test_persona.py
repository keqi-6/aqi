"""PERSONA-1：card 是 traits 真源，state 只是投影。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-persona-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-persona-d-"))
from aqi.core import store as _S
_S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-persona-db-"), "store.db")
from aqi.mind import card
from aqi.core import runtime


def _with_runtime(fn):
    old_load, old_save = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        return fn(mem)
    finally:
        runtime.load, runtime.save = old_load, old_save


def test_sync_state_projects_card_traits():
    def go(mem):
        core_before = dict(card.load()["core"])
        card.add("traits", "遇事先看水")
        st = card.sync_state()
        assert st["traits"] == card.load()["grown"]["traits"], st
        assert st["persona_source"] == "card"
        assert card.load()["core"] == core_before
    _with_runtime(go)


def test_persona_view_has_single_core_and_delta():
    def go(mem):
        card.add("traits", "先看方向")
        p = card.persona()
        assert p["core"]["name"] == "阿栖"
        assert "先看方向" in p["grown"]["traits"]
        assert p["text"]
    _with_runtime(go)


if __name__ == "__main__":
    test_sync_state_projects_card_traits()
    test_persona_view_has_single_core_and_delta()
    print("persona tests ok")
