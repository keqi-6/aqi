"""QQ 输出形状：不 3 条挤 1 气泡、不诡异空行（10-28 14:21 现场）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.social import humanize


def test_blank_line_collapsed():
    assert humanize.shape("a\n\nb") == "a\nb"
    assert humanize.shape("a\n\n\nb") == "a\nb"


def test_three_parts_capped_to_two():
    assert humanize.shape("a\n\nb\n\nc") == "a\nb；c"
    assert humanize.shape("a\nb\nc\nd") == "a\nb；c；d"


def test_single_line_unchanged():
    assert humanize.shape("桥头看鱼") == "桥头看鱼"
    assert humanize.shape("") == ""


def test_no_edge_blank_lines():
    t = humanize.shape("\n\na\n\nb\n\n")
    assert t == "a\nb", repr(t)
    assert not t.startswith("\n") and not t.endswith("\n")


def test_private_keeps_parts():
    # 私聊不限段数：只去空行，不合并
    assert humanize.shape("a\n\nb\n\nc", 0) == "a\nb\nc"


def test_max_parts_one():
    assert humanize.shape("a\n\nb\n\nc", max_parts=1) == "a；b；c"


def test_plugin_uses_shape():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "from aqi.social import output as _out" in src and "_out.prepare(" in src, \
        "输出层必须调用 output.prepare 收口"


if __name__ == "__main__":
    test_blank_line_collapsed()
    test_three_parts_capped_to_two()
    test_single_line_unchanged()
    test_no_edge_blank_lines()
    test_private_keeps_parts()
    test_max_parts_one()
    test_plugin_uses_shape()
    print("output shape tests ok")
