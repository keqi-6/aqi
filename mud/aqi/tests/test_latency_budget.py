"""P2：可选改写要有时间预算，慢轮不再叠加两趟 LLM。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social.latency import should_rewrite


def test_slow_turn_skips_rewrite():
    assert should_rewrite(8.0, 3) is False
    assert should_rewrite(6.1, 3) is False


def test_fast_turn_with_ai_score_rewrites():
    assert should_rewrite(3.0, 3) is True


def test_low_score_skips():
    assert should_rewrite(3.0, 1) is False


if __name__ == "__main__":
    test_slow_turn_skips_rewrite()
    test_fast_turn_with_ai_score_rewrites()
    test_low_score_skips()
    print("latency budget tests ok")
