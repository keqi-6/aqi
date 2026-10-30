"""M20g：已知的床如果不可达，仍然要把“床”列为探索缺口。

真实现场（2026-10-30 16:35）：places.sleep=['西厢房']，但
route.steps('未明谷','西厢房') 为空；explore.search_needs() 返回 []，
stuck=False，所以“困 0.95”不会推动探索。
参考：genagents plan.py 长目标分解、Voyager action.py 按当前观察判断、
systemd service_enter_dead（配置存在≠可用）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import explore, route


def _state():
    return {"location": "未明谷", "hp_num": {"water": 300, "food": 300}}


def _world():
    return {"drives": {"困": 0.95}, "water_here": "未明谷", "food_here": "未明谷"}


def test_known_but_unreachable_bed_is_a_need():
    ok, os_ = explore.known_places, route.steps
    explore.known_places = lambda kind: ["西厢房"] if kind == "sleep" else []
    route.steps = lambda frm, to: []
    try:
        out = explore.search_needs(_state(), _world())
    finally:
        explore.known_places, route.steps = ok, os_
    assert "床" in out, out


def test_known_reachable_bed_is_not_a_need():
    ok, os_ = explore.known_places, route.steps
    explore.known_places = lambda kind: ["西厢房"] if kind == "sleep" else []
    route.steps = lambda frm, to: [("west", "西厢房")] if to == "西厢房" else []
    try:
        out = explore.search_needs(_state(), _world())
    finally:
        explore.known_places, route.steps = ok, os_
    assert "床" not in out, out


if __name__ == "__main__":
    test_known_but_unreachable_bed_is_a_need()
    test_known_reachable_bed_is_not_a_need()
    print("explore unreachable bed tests ok")
