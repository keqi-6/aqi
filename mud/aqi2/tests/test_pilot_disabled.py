"""P3-E：pilot 默认不独立跑；aqi2/loop 标记 test-only。"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def test_pilot_default_off():
    src = open(os.path.join(ROOT, "pilot_loop.sh"), encoding="utf-8").read()
    assert "AQI_ENABLE_PILOT" in src
    assert "exit 0" in src


def test_loop_is_test_only():
    src = open(os.path.join(ROOT, "aqi2", "loop.py"), encoding="utf-8").read()
    assert "TEST ONLY" in src


if __name__ == "__main__":
    test_pilot_default_off()
    test_loop_is_test_only()
    print("pilot disabled tests ok")
