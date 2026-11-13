"""need 来自 plan/意图字段，不从 goal 文本猜（程序不替她判断含义）。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-need-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-need-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-need-db-"), "store.db")
from aqi.mind import behavior, ops


def test_pre_does_not_guess_from_text():
    pre = behavior._pre("去喝水", {}, {}, [])
    assert "need" not in pre, pre


def test_pre_reads_plan_need():
    w = {"plan": {"goal": "去喝水", "need": "water"}}
    pre = behavior._pre("去喝水", {}, w, [])
    assert pre.get("need") == "water"


def test_ops_resolve_without_need_returns_empty():
    assert ops._resolve("去喝水", {"location": "某处"}, {}) == {}


def test_instantiate_consume_drink_for_hulu():
    out = ops.instantiate([{"op": "consume", "item": "hulu"}], {}, {}, goal="随便")
    assert out == ["drink hulu"]


if __name__ == "__main__":
    test_pre_does_not_guess_from_text()
    test_pre_reads_plan_need()
    test_ops_resolve_without_need_returns_empty()
    test_instantiate_consume_drink_for_hulu()
    print("need-from-plan tests ok")
