"""R3：背包数量必须跨帧保留（生产观察层的回填规则漏了它）。

来源：用户 12:2x「确定，去修吧」；M9 当时改的是 aqi2/persist（该目录已随 aqi2 合并删除）—— 那条路只被
「TEST ONLY」的 aqi2/loop 调用，生产是 CLIBody(Body).snapshot → observer.observe。
现场：12:01 有 `i`（`钢剑×3`），但当前 world.last_state 里 inventory 有值、
inventory_counts=None —— 数量在下一帧就被 observer 抹掉了。
参考：Voyager@55e45a8 action_template.txt（Inventory xx/36 每步都在）。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r3-rt-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r3-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
from aqi.game.observer import Observer


class _Body:
    def __init__(self, st):
        self.st = st

    def snapshot(self, full=None):
        return dict(self.st)


def _prev(counts, inv=("Gang jian", "Shaodaozi")):
    runtime.save("world", {"last_state": {"location": "酒铺", "inventory": list(inv),
                                          "inventory_counts": dict(counts)}})


def test_counts_survive_a_frame_without_i():
    _prev({"Gang jian": 3, "Shaodaozi": 20})
    st, raw = Observer(_Body({"location": "酒铺", "look_ok": True, "room": "酒铺"})).observe(full=False)
    assert st.get("inventory_counts") == {"Gang jian": 3, "Shaodaozi": 20}, st.get("inventory_counts")


def test_new_i_replaces_counts_instead_of_merging_stale():
    _prev({"Gang jian": 3})
    st, raw = Observer(_Body({"location": "酒铺", "look_ok": True, "room": "酒铺",
                              "inventory": ["Gang jian", "Jitui"],
                              "inventory_counts": {"Gang jian": 1}})).observe(full=True)
    assert st.get("inventory_counts") == {"Gang jian": 1}, st.get("inventory_counts")


def test_no_prev_counts_is_empty_dict_not_missing():
    runtime.save("world", {"last_state": {"location": "酒铺"}})
    st, raw = Observer(_Body({"location": "酒铺", "look_ok": True, "room": "酒铺"})).observe(full=False)
    assert st.get("inventory_counts") == {}, st.get("inventory_counts")


if __name__ == "__main__":
    test_counts_survive_a_frame_without_i()
    test_new_i_replaces_counts_instead_of_merging_stale()
    test_no_prev_counts_is_empty_dict_not_missing()
    print("observer inventory-count tests ok")
