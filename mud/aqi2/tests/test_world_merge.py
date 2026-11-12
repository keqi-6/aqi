"""R#15：world 只有一个写者，内存即真相——合并语义必须退役。

来龙去脉：_merge_world 是 10-29（bcd9fef）为对付第二写者 aqi2/persist.py 写的，
它当时会在同一个 world 文件里写 last_observed_at / last_state / command_log /
help_cache。persist.py 已在 ad27ec9 删掉，现在生产路径上写 world 的只有
brain._save_world，而它落盘后立刻 world.clear(); world.update(merged)
（brain.py:110-111），内存与磁盘本来就恒等。

合并语义在单写者下不是“更安全”，而是 bug 来源：内存里 pop 掉的键会被磁盘旧值
复活。真机顺序是 turn.py:146 写 turn_results → checkpoint 落盘 → brain.py:280
pop 掉本轮结果 → brain.py:426 再落盘；合并让 turn_results 回到内存，下一轮
_record 又把它当本轮结果吃一遍（见本文件 test_popped_key_does_not_resurrect）。
"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r15-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r15-data-"))
os.environ.setdefault("AQI_MUD_CLI", "0")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
import brain


def test_popped_key_does_not_resurrect():
    """内存里删掉的键，落盘后不能从磁盘回来。"""
    runtime.save("world", {"turn_results": [{"cmd": "drink hulu", "ok": True}],
                           "last_state": {"location": "甲"}})
    world = runtime.load("world", {})
    consumed = world.pop("turn_results", None)
    assert consumed is not None
    brain._save_world(world)
    assert "turn_results" not in world, "内存里的键被磁盘旧值复活了"
    assert "turn_results" not in runtime.load("world", {}), "磁盘上的键没被真正删掉"
    # 下一轮不能吃到上一轮的结果
    assert world.pop("turn_results", None) is None


def test_brain_owned_key_missing_stays_missing():
    """brain 独占键（brain.py:88）靠“缺了就删”维持，不能靠墓碑绕。"""
    runtime.save("world", {"quest_report": True, "quest_report_ts": 1.0, "jq_receipt": "x"})
    world = runtime.load("world", {})
    for k in ("quest_report", "quest_report_ts", "jq_receipt"):
        world.pop(k, None)
    brain._save_world(world)
    saved = runtime.load("world", {})
    assert "quest_report" not in saved and "jq_receipt" not in saved, saved


def test_save_does_not_inject_keys_nobody_wrote():
    """不再凭 cur 补 command_log/help_cache 这类没人写的键。"""
    runtime.save("world", {"command_log": {"look": {"at": 1.0, "n": 1}}, "help_cache": {}})
    world = runtime.load("world", {})
    for k in ("command_log", "help_cache"):
        world.pop(k, None)
    brain._save_world(world)
    saved = runtime.load("world", {})
    assert "command_log" not in saved and "help_cache" not in saved, saved


def test_save_world_round_trips_everything_brain_wrote():
    """内存里写了什么，磁盘上就是什么（单写者的正命题）。"""
    runtime.save("world", {})
    world = runtime.load("world", {})
    world.update({"last_state": {"location": "乙", "look_at": 200.0},
                  "last_observed_at": 200.0, "last_observation_source": "aqi.brain",
                  "log": [{"t": "10:00"}], "stay_count": 3})
    brain._save_world(world)
    saved = runtime.load("world", {})
    assert saved["last_state"]["location"] == "乙"
    assert saved["last_observed_at"] == 200.0
    assert saved["stay_count"] == 3
    assert saved == world, "落盘后内存与磁盘必须恒等"


def test_stale_disk_value_does_not_win():
    """磁盘上的旧帧不能盖掉内存里刚观测到的新帧。"""
    runtime.save("world", {"last_state": {"location": "旧", "look_at": 100.0},
                           "last_observed_at": 100.0})
    world = runtime.load("world", {})
    world.update({"last_state": {"location": "新", "look_at": 300.0},
                  "last_observed_at": 300.0})
    brain._save_world(world)
    saved = runtime.load("world", {})
    assert saved["last_state"]["location"] == "新", saved
    assert saved["last_observed_at"] == 300.0


if __name__ == "__main__":
    test_popped_key_does_not_resurrect()
    test_brain_owned_key_missing_stays_missing()
    test_save_does_not_inject_keys_nobody_wrote()
    test_save_world_round_trips_everything_brain_wrote()
    test_stale_disk_value_does_not_win()
    print("world single-writer tests ok")
