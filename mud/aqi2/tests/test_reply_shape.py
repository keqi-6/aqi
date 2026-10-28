"""P2：空/纯空白回复不发送；分段交给 AstrBot。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social.reply import has_content


def test_empty_and_whitespace_are_not_content():
    assert has_content("") is False
    assert has_content("   \n\t ") is False


def test_real_text_has_content():
    assert has_content("在桥头看鱼") is True


if __name__ == "__main__":
    test_empty_and_whitespace_are_not_content()
    test_real_text_has_content()
    print("reply shape tests ok")
