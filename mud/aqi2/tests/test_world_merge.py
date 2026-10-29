"""T4：brain 只合并自己这一回合的 world 字段，不整文件覆盖别的写者。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-t4-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-t4-data-"))
os.environ.setdefault("AQI_MUD_CLI", "0")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
import brain


def test_merge_keeps_newer_external_fields():
    cur = {
        "last_observed_at": 200.0, "last_observation_source": "aqi2.cli",
        "last_proactive_ts": 300.0,
        "last_state": {"look_at": 200.0, "water": 1, "location": "新观测"},
        "command_log": {"look": {"at": 200.0, "n": 2}, "hp": {"at": 190.0, "n": 1}},
        "help_cache": {"top": {"at": 200.0, "text": "新"}},
        "brain_key": 1,
    }
    fresh = {
        "last_observed_at": 100.0,
        "last_state": {"look_at": 100.0, "water": 2, "location": "旧回合"},
        "command_log": {"look": {"at": 100.0, "n": 1}, "ask": {"at": 150.0, "n": 1}},
        "help_cache": {"top": {"at": 100.0, "text": "旧"}},
        "brain_key": 2,
    }
    m = brain._merge_world(cur, fresh)
    assert m["last_observed_at"] == 200.0
    assert m["last_observation_source"] == "aqi2.cli"
    assert m["last_proactive_ts"] == 300.0
    assert m["last_state"]["location"] == "新观测"
    assert m["command_log"]["look"]["n"] == 2 and m["command_log"]["ask"]["n"] == 1
    assert m["help_cache"]["top"]["text"] == "新"
    assert m["brain_key"] == 2


def test_save_world_does_not_drop_concurrent_update():
    runtime.save("world", {"a": 1, "last_proactive_ts": 300.0})
    w = {"a": 2, "b": 3}
    brain._save_world(w)
    saved = runtime.load("world")
    assert saved["a"] == 2 and saved["b"] == 3
    assert saved["last_proactive_ts"] == 300.0


if __name__ == "__main__":
    test_merge_keeps_newer_external_fields()
    test_save_world_does_not_drop_concurrent_update()
    print("world merge tests ok")
