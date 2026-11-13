"""P2a：纯分段函数，群 0–3 条、私聊不限、无空行。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-split-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-splitd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_split


def test_group_three_lines_are_three_messages():
    assert qq_split.split("一\n二\n三", group=True) == ["一", "二", "三"]


def test_group_four_lines_merge_into_three():
    assert qq_split.split("一\n二\n三\n四", group=True) == ["一", "二", "三；四"]


def test_private_keeps_four_lines():
    assert qq_split.split("一\n二\n三\n四", group=False) == ["一", "二", "三", "四"]


def test_blank_lines_are_removed():
    assert qq_split.split("一\n\n二\n \n三", group=True) == ["一", "二", "三"]


def test_empty_is_empty():
    assert qq_split.split("", group=True) == []
    assert qq_split.split("  \n \n", group=True) == []


def test_single_line_stays_one():
    assert qq_split.split("就这一句", group=True) == ["就这一句"]


def test_no_empty_segments():
    out = qq_split.split("一\n\n二\n\n三\n\n四", group=True)
    assert len(out) == 3 and all(x.strip() for x in out), out


if __name__ == "__main__":
    test_group_three_lines_are_three_messages()
    test_group_four_lines_merge_into_three()
    test_private_keeps_four_lines()
    test_blank_lines_are_removed()
    test_empty_is_empty()
    test_single_line_stays_one()
    test_no_empty_segments()
    print("qq split tests ok")
