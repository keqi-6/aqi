"""traits 的合并由 LLM 输出列表替换，程序只做去重/截断。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-card-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-card-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import card


def test_set_traits_replaces_and_dedupes():
    card.set_traits(["渴了先找水", "渴了先找水", "问路会一次问清"])
    assert card.load()["grown"]["traits"] == ["渴了先找水", "问路会一次问清"]


def test_set_traits_caps_at_eight():
    card.set_traits([f"性子{i}" for i in range(12)])
    assert len(card.load()["grown"]["traits"]) == 8


if __name__ == "__main__":
    test_set_traits_replaces_and_dedupes()
    test_set_traits_caps_at_eight()
    print("card traits tests ok")
