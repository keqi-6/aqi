"""P2：空/纯空白回复不发送；分段交给统一输出契约。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import output


def test_empty_and_whitespace_are_not_content():
    assert output.prepare("", group=True) == ""
    assert output.prepare("   \n\t ", group=True) == ""


def test_real_text_has_content():
    assert output.prepare("在桥头看鱼", group=True) == "在桥头看鱼"


if __name__ == "__main__":
    test_empty_and_whitespace_are_not_content()
    test_real_text_has_content()
    print("reply shape tests ok")
