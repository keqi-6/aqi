"""R#17：world 里两个零写者的键，连读者一起删。

command_log / help_cache 的最后写者是 aqi2/persist.py:209-225，它随 ad27ec9
（冷修复，删掉多代并存）一起删了。删写者时没同步删读者，于是 mind.py 里留下
两个读点，往 prompt 塞「命令说明」「试过的命令」两段：

- help_cache 生产数据是 {}；
- command_log 生产数据是 2026-10-30 04:42 的一条 look，距今 13 天没动过。

它们看着像和「动作经验」重复，其实不是：_action_brief() 读的是
actions.brief(5)，而 actions 有活跃写者（learning.py:201、
action_runner.py:239 的 learn_help、plugins/stage_learn/main.py:7）。所以这是
新实现活着、旧实现断了写者还留着读者——不是两套并行。

参考 generative_agents@fe05a71 plan.py 与 letta@8816d3a summarizer：概念块必须
由当轮产出，没有产出的段不该占 prompt 的位置。
"""
import json
import os
import re
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r17-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r17-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)

MIND_SRC = os.path.join(MUD, "aqi", "mind", "mind.py")


def _mind_source():
    with open(MIND_SRC, encoding="utf-8") as f:
        return f.read()


def test_world_has_no_reader_for_help_cache():
    src = _mind_source()
    assert "help_cache" not in src, "help_cache 已经没有写者，读取者应一并删除"


def test_world_has_no_reader_for_command_log():
    src = _mind_source()
    assert "command_log" not in src, "command_log 已经没有写者，读取者应一并删除"


def test_prompt_no_longer_carries_the_two_empty_blocks():
    from aqi.mind import mind
    seen = {}

    class Fake:
        @staticmethod
        def chat(messages, **kw):
            seen["user"] = messages[1]["content"]
            return '{"think":"看看","action":"idle"}'

    old_chat = mind._llmcfg.chat
    mind._llmcfg.chat = Fake.chat
    try:
        st = {"location": "A", "hp_num": {"water": 100, "food": 100},
              "exits": [], "screen": "", "inventory": [], "room_items": [], "npcs": []}
        # 就算调用方塞了这两个键进来，也不该再出现在 prompt 里
        w = {"help_cache": {"top": {"topics": ["list", "maps"]}},
             "command_log": {"look": {"n": 2, "parse_status": "parsed", "at": 1}}}
        mind.decide(st, w, {"口渴": 0.2})
        ctx = json.loads(seen["user"])
        assert "命令说明" not in ctx, ctx.keys()
        assert "试过的命令" not in ctx, ctx.keys()
        # 真正有写者的那一段必须还在
        assert "动作经验" in ctx
    finally:
        mind._llmcfg.chat = old_chat


def test_action_brief_still_reads_the_live_sqlite_store():
    """删的是 world 旁路，不是「动作经验」本身。"""
    src = _mind_source()
    assert "_action_brief" in src
    assert "actions.brief" in src


if __name__ == "__main__":
    test_world_has_no_reader_for_help_cache()
    test_world_has_no_reader_for_command_log()
    test_prompt_no_longer_carries_the_two_empty_blocks()
    test_action_brief_still_reads_the_live_sqlite_store()
    print("R#17 tests ok")
