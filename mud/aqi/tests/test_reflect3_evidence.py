"""P0-3：reflect3 的 chapter/self_story 必须有材料证据，不能写没发生的动作。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import reflect3


def test_chapter_requires_exact_material_evidence():
    from aqi.world import map as wm
    old = wm.load
    wm.load = lambda: {"rooms": {"未明谷": {}, "酒铺": {}}}
    material = "可引用的动作：fill hulu@未明谷(成)|你将葫芦装满清水。\n位置：未明谷"
    try:
        assert reflect3.chapter_ok("在未明谷灌满葫芦", "你将葫芦装满清水。", material) is True
        assert reflect3.chapter_ok("在酒铺里灌满葫芦", "你将葫芦装满清水。", material) is False
        assert reflect3.chapter_ok("在酒铺里灌满葫芦", "", material) is False
        assert reflect3.chapter_ok("在未明谷灌满葫芦", "没发生过的原文", material) is False
    finally:
        wm.load = old


def test_short_evidence_is_not_enough():
    material = "酒铺"
    assert reflect3.chapter_ok("在酒铺", "酒铺", material) is False


if __name__ == "__main__":
    test_chapter_requires_exact_material_evidence()
    test_short_evidence_is_not_enough()
    print("reflect3 evidence tests ok")
