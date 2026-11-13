"""登录判据：能不能解析出一个房间，而不是靠“欢迎语/出口行”短语表。

真机 2026-10-29 青石桥头原文只有「这里唯一的方向有 north。」；旧判据写死
「这里明显的方向」，在单出口房间重启身体会被判成「MUD 登录未完成」。
现在登录判据复用语解析层：读不出房间就不算进游戏。
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.transport import mud as transport

MULTI = "未明谷 - \n    山谷。\n    这里明显的方向有 west、south 和 east。\n> "
SINGLE = "青石桥头 - \n    断桥。\n    这里唯一的方向有 north。\n> "


def test_room_in_both_exit_phrasings():
    assert transport.room_in(MULTI) == "未明谷"
    assert transport.room_in(SINGLE) == "青石桥头"


def test_not_a_room():
    assert transport.room_in("请输入您的英文名字：") == ""
    assert transport.room_in("") == ""
    assert transport.room_in("密码错误\n> ") == ""


if __name__ == "__main__":
    test_room_in_both_exit_phrasings()
    test_not_a_room()
    print("transport login tests ok")
