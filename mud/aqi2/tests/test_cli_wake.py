"""MUD 内 tell/被攻击 → 请求提前醒一轮（传输层事件，不做语义判断）。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ["AQI_WAKE"] = os.path.join(tempfile.mkdtemp(prefix="aqi-wake-"), "wake")
from aqi2 import cli_service


def test_tell_requests_wake():
    assert cli_service._should_wake("张三告诉你：在吗？\n> ")


def test_attack_requests_wake():
    assert cli_service._should_wake("李四的攻击打中了你。\n> ")


def test_look_does_not_wake():
    assert not cli_service._should_wake("集镇小道\n这里明显的方向有 north、south。\n> ")


if __name__ == "__main__":
    test_tell_requests_wake()
    test_attack_requests_wake()
    test_look_does_not_wake()
    print("cli wake tests ok")
