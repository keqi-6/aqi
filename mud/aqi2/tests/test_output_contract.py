"""P5a：QQ 输出形状只由一个契约决定。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import output


def test_group_three_parts_no_blank():
    t = "第一句\n\n第二句\n第三句\n第四句"
    r = output.prepare(t, group=True)
    assert r == "第一句\n第二句\n第三句；第四句", repr(r)
    assert "\n\n" not in r
    assert len(r.split("\n")) == 3


def test_private_keeps_parts():
    t = "第一句\n\n第二句\n第三句"
    r = output.prepare(t, group=False)
    assert r == "第一句\n第二句\n第三句", repr(r)


def test_single_trailing_period_removed():
    assert output.prepare("好。", group=True) == "好"
    assert output.prepare("好。再见。", group=True) == "好。再见。"


def test_empty_is_empty():
    assert output.prepare("", group=True) == ""
    assert output.prepare("  \n ", group=False) == ""


if __name__ == "__main__":
    test_group_three_parts_no_blank()
    test_private_keeps_parts()
    test_single_trailing_period_removed()
    test_empty_is_empty()
    print("output contract tests ok")
