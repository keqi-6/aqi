"""P1：Observation → world.last_state 的隔离测试。

所有写入走内存 runtime 替身，禁止碰 production world.json。
"""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi2.observe import parse
from aqi2 import persist
from aqi.core import runtime

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "cli_capture.jsonl")


def raw(cmd):
    for line in open(FIX, encoding="utf-8"):
        r = json.loads(line)
        if r["cmd"] == cmd:
            return r["raw"]
    return ""


def with_mem(fn):
    old_load, old_save = runtime.load, runtime.save
    mem = {"world": {"last_state": {"custom": "keep"}}}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        return fn(mem)
    finally:
        runtime.load, runtime.save = old_load, old_save


def test_look():
    def go(mem):
        persist.record(parse("look", raw("look")))
        w = mem["world"]; st = w["last_state"]
        assert st["location"] == "柳秀山庄正厅"
        assert "east" in st["exits"] and "A shu" in st["npcs"]
        assert st["observation_source"] == "aqi2.cli"
        assert st["observed_at"] > 0 and w["last_observed_at"] == st["observed_at"]
        assert st["look_at"] == st["observed_at"]
        assert st["custom"] == "keep"          # 未观测字段不被清空
        assert "你走进此屋" in st["desc"]
    with_mem(go)


def test_hp_and_inventory():
    def go(mem):
        persist.record(parse("hp", raw("hp")))
        st = mem["world"]["last_state"]
        assert st["hp_num"]["water"] == 0 and st["hp_num"]["food"] == 131
        assert st["body_at"] == st["observed_at"]
        assert st["status_text"] and "疲倦" in st["status_text"]
        persist.record(parse("i", raw("i")))
        st = mem["world"]["last_state"]
        assert "Hulu" in st["inventory"] and "Ye guo" in st["inventory"]
        assert st["inventory_count"] == len(st["inventory"])
    with_mem(go)


def test_jq_score_time():
    def go(mem):
        persist.record(parse("jq", raw("jq")))
        w = mem["world"]
        assert "票号" in w["jq_hint"] and w["jq_ts"] > 0
        persist.record(parse("score", raw("score")))
        assert w["last_state"]["score"].get("deposit")
        persist.record(parse("time", raw("time")))
        assert w["last_state"]["game_time"].get("beijing")
    with_mem(go)


def test_jq_skips_noise():
    o = parse("jq", "【谣言】某人: 听说渡远在百晓生任务中获得一颗风☆玄冰!\n到票号把钱都给取出来\n> ")
    assert o.get("task") == "到票号把钱都给取出来"
    assert "谣言" not in o.get("task")


def test_jq_does_not_refresh_body_age():
    from aqi2.observe.model import Observation
    def go(mem):
        old = time.time() - 120
        mem["world"]["last_state"] = {"body_at": old, "observed_at": old}
        persist.record(Observation(cmd="jq", raw="到票号把钱都给取出来\n> ",
                                   parsed={"task": "到票号把钱都给取出来"}))
        st = mem["world"]["last_state"]
        assert st["body_at"] == old                 # jq 不能把身体观测刷新
        assert st["observed_at"] > old
        assert st["jq_at"] == st["observed_at"]
    with_mem(go)


def test_help_cache_and_command_log():
    def go(mem):
        persist.record(parse("help", "faq：常见问题\ncmds：命令说明\n"))
        w = mem["world"]
        assert "top" in w["help_cache"]
        assert "faq" in w["help_cache"]["top"]["topics"]
        persist.record(parse("dance", "你跳了一支舞。\n> "))
        assert w["command_log"]["dance"]["parse_status"] == "raw"
        assert w["command_log"]["dance"]["n"] == 1
        persist.record(parse("dance", "你又跳了一支。\n> "))
        assert w["command_log"]["dance"]["n"] == 2
    with_mem(go)


def test_error_does_not_clear():
    from aqi2.observe.model import Observation
    def go(mem):
        mem["world"]["last_state"] = {"location": "A", "water": 10}
        persist.record(Observation(cmd="look", raw="", error="parse failed"))
        st = mem["world"]["last_state"]
        assert st["location"] == "A" and st["water"] == 10
        assert st["last_observation_error"] == "parse failed"
    with_mem(go)


def test_selfstate_freshness():
    from aqi.mind import selfstate
    def go(mem):
        now = time.time()
        mem["world"] = {"last_state": {"location": "A", "observed_at": now - 120,
                                       "hp_num": {"water": 100, "food": 200}}}
        selfstate.tick(mem["world"], mem["world"]["last_state"])
        b = selfstate.brief()
        assert "观测" in b and "2分钟前" in b
    with_mem(go)


def test_empty_look_does_not_refresh_observed_at():
    """空回显不是观测：不得刷新 observed_at / look_at / last_observed_at。"""
    from aqi2.observe.model import Observation
    def go(mem):
        old = time.time() - 120
        mem["world"]["last_state"] = {"location": "旧房", "observed_at": old, "look_at": old}
        mem["world"]["last_observed_at"] = old
        persist.record(Observation(cmd="look", raw="", parsed={}))
        st = mem["world"]["last_state"]
        assert st["observed_at"] == old
        assert st["look_at"] == old
        assert mem["world"]["last_observed_at"] == old
        assert st["last_attempt_status"] == "unknown"
        assert st["last_observation_error"] == "empty_raw"
        assert st["last_attempt_at"] > old
    with_mem(go)


def test_partial_look_without_room_does_not_refresh():
    """只有 desc/聊天、没有房间的 look 也不是成功观测。"""
    from aqi2.observe.model import Observation
    def go(mem):
        old = time.time() - 120
        mem["world"]["last_state"] = {"location": "旧房", "observed_at": old, "look_at": old}
        persist.record(Observation(cmd="look", raw="【谣言】某人: 听说有事。\n> ",
                                   parsed={"desc": "【谣言】某人: 听说有事。"}))
        st = mem["world"]["last_state"]
        assert st["observed_at"] == old
        assert st["look_at"] == old
        assert st["last_attempt_status"] == "parsed"
        assert st["last_observation_error"] == "no_room"
    with_mem(go)


def test_selfstate_marks_stale_body():
    """场景新、身体旧时，brief 必须说明水食是上次看到的。"""
    from aqi.mind import selfstate
    def go(mem):
        now = time.time()
        mem["world"] = {"last_state": {
            "location": "柳秀山庄正厅", "observed_at": now - 60, "look_at": now - 60,
            "hp_at": now - 3600, "hp_num": {"water": 114, "food": 202}}}
        selfstate.tick(mem["world"], mem["world"]["last_state"])
        b = selfstate.brief()
        assert "上次" in b
    with_mem(go)


if __name__ == "__main__":
    test_look(); test_hp_and_inventory(); test_jq_score_time(); test_jq_skips_noise()
    test_jq_does_not_refresh_body_age(); test_help_cache_and_command_log()
    test_error_does_not_clear(); test_selfstate_freshness()
    test_empty_look_does_not_refresh_observed_at()
    test_partial_look_without_room_does_not_refresh()
    test_selfstate_marks_stale_body()
    print("aqi2 persist tests ok")
