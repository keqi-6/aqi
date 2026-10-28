"""ContextPack：只读、可解释、不写第二份状态。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
from aqi2 import context


def test_build_has_task_route_gaps_ask_and_is_readonly():
    old_load, old_save = runtime.load, runtime.save
    mem = {
        "intentions": [{"id": "i1", "goal": "去票号", "status": "active",
                        "progress": 0.2, "last": 1, "created": 1, "ttl": 999999999}],
        "info_gaps": {"water_location": {"goal": "找水", "known": "", "asked": ["A shu:水"]}},
    }
    runtime.load = lambda k, d=None: mem.get(k, d)
    def boom(*a, **k):
        raise AssertionError("context.build 不应写 runtime")
    runtime.save = boom
    try:
        st = {"location": "柳秀山庄正厅", "water": 0, "food": 0,
              "inventory": ["Hulu"], "exits": ["east", "west"]}
        w = {"jq_hint": "到票号把钱都给取出来",
             "help_cache": {"top": {"topics": ["list", "maps"]}},
             "npc_topics": {"You kunyi": {"topics": ["葫芦", "闯荡江湖"]}},
             "npc_ask_attempts": {"You kunyi": {"水": {"status": "no_info", "listed": False}}},
             "command_log": {"look": {"n": 2, "parse_status": "parsed"}}}
        text = context.build(st, w)
        assert "到票号" in text
        assert "You kunyi" in text and "葫芦" in text
        assert "list" in text
        assert "找水" in text or "水" in text
        assert "no_info" in text and "水" in text     # 让她知道问过、没信息
        assert "同房间" in text and "打断" in text   # 世界限制是知识，不是硬拦
    finally:
        runtime.load, runtime.save = old_load, old_save


def test_build_tolerates_missing_modules():
    old = (runtime.load, runtime.save)
    runtime.load = lambda k, d=None: {}
    runtime.save = lambda *a, **k: None
    try:
        text = context.build({}, {})
        assert isinstance(text, str)
    finally:
        runtime.load, runtime.save = old


if __name__ == "__main__":
    test_build_has_task_route_gaps_ask_and_is_readonly()
    test_build_tolerates_missing_modules()
    print("context tests ok")
