"""M20h：bad_dir 是房间级提示，换房必须清掉，不能跨房注入。

真实现场（2026-10-30 16:35）：在未明谷 exits=south/east/west，却仍带着
酒铺的 `bad_dir`：“这间房没有 south，能走的是 ['northwest']”。
参考：Voyager action.py 每轮重写 Execution error、genagents scratch.py
当前字段、systemd 旧失败状态可被新状态替代。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import commands


def test_sanitize_records_room_for_bad_dir():
    w = {}
    state = {"location": "酒铺", "exits": ["northwest"]}
    out = commands.sanitize(["south"], state, w)
    assert out == [], out
    assert "south" in w.get("bad_dir", ""), w
    assert w.get("_bad_dir_room") == "酒铺", w


def test_clear_when_room_changes():
    w = {"bad_dir": "酒铺的旧提示", "_bad_dir_room": "酒铺"}
    commands.clear_room_advice(w, "未明谷")
    assert w.get("bad_dir") == "", w
    assert w.get("_bad_dir_room") == "未明谷", w


def test_keep_when_same_room():
    w = {"bad_dir": "酒铺的旧提示", "_bad_dir_room": "酒铺"}
    commands.clear_room_advice(w, "酒铺")
    assert w.get("bad_dir") == "酒铺的旧提示", w


if __name__ == "__main__":
    test_sanitize_records_room_for_bad_dir()
    test_clear_when_room_changes()
    test_keep_when_same_room()
    print("bad_dir room tests ok")
