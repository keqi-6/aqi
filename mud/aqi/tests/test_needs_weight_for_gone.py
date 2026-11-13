"""R#19：删掉 weight_for——它唯一的调用者已被删除。

weight_for（把马斯洛分层权重乘到效用项上）在 a292e4e 引入时是有调用者的：
aqi/mind/utility.py:157-158 调它。d8ad4b4 删 utility.py（程序打分层被否决，
9073103 之后 stage_select 不再算分，mind 只在 prompt 里如实描述可得物）时，
没有一起处理 weight_for，于是它成了孤儿函数：留着会让人以为分层权重在影响
决策，实际一点没影响。

注意区分：needs.assess() 算出的 weights 仍然活着，它作为「需求层级」进
prompt 给 LLM 看（mind.py:201）。删的是「把权重乘到程序打分上」这条路线，
不是「把需求层级告诉她」这条。
"""
import os
import re
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r19-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r19-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)

NEEDS_SRC = os.path.join(MUD, "aqi", "mind", "needs.py")


def _needs_source():
    with open(NEEDS_SRC, encoding="utf-8") as f:
        return f.read()


def test_weight_for_is_gone():
    assert "weight_for" not in _needs_source(), \
        "weight_for 的唯一调用者 utility.py 已在 d8ad4b4 删除"


def test_needs_module_still_imports_and_assesses():
    """删一个死函数不能让模块本身坏掉。"""
    from aqi.mind import needs
    st = {"hp_num": {"water": 200, "max_water": 300, "food": 200, "max_food": 300}}
    a = needs.assess({"drives": {"口渴": 0.5}}, st)
    assert a["levels"] and len(a["levels"]) == 5
    assert "weights" in a and "dominant" in a


def test_needs_layers_still_reach_the_prompt():
    """「需求层级」仍然进 prompt：删的是程序打分那条路，不是告知。"""
    import json
    from aqi.mind import mind
    seen = {}

    class Fake:
        @staticmethod
        def chat(messages, **kw):
            seen["user"] = messages[1]["content"]
            return '{"think":"看看","action":"idle"}'

    old = mind._llmcfg.chat
    mind._llmcfg.chat = Fake.chat
    try:
        st = {"location": "A", "hp_num": {"water": 100, "food": 100},
              "exits": [], "screen": "", "inventory": [], "room_items": [], "npcs": []}
        w = {"needs": {"levels": [{"name": "生理", "level": 1, "deficit": 0.6}],
                       "dominant": "生理", "weights": {"生理": 1.0}}}
        mind.decide(st, w, {"口渴": 0.5})
        ctx = json.loads(seen["user"])
        assert ctx.get("需求层级"), ctx.keys()
    finally:
        mind._llmcfg.chat = old


if __name__ == "__main__":
    test_weight_for_is_gone()
    test_needs_module_still_imports_and_assesses()
    test_needs_layers_still_reach_the_prompt()
    print("R#19 tests ok")
