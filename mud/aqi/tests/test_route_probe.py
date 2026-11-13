"""M20e：R4 单 candidate 下，远目的地先走一段探路，不整段放弃。

真实现场（2026-10-30 16:35，修完反向 stale 后）：
- 未明谷 -> 尚武堂 需要 2 条 candidate，route.steps() 为空；
- 集镇小道2 -> 尚武堂 只需 1 条 candidate，是可行的下一段。
- 要求：每一步最多跨 1 条 candidate；到 candidate 目标就停，下一轮重规划。

参考：Voyager action.py:130-166（执行一段→观察→再决策）、
generative_agents plan.py:521-595（长动作分解为短段）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import route


def _fake_graph():
    edges = {
        "A": {"north": "B"},
        "B": {"north": "C"},
        "C": {"north": "D"},
        "X": {"east": "Y"},
    }
    costs = {"A|north": 0, "B|north": 1, "C|north": 1, "X|east": 1}
    cand = {"B|north", "C|north", "X|east"}
    return edges, {}, costs, cand


def test_probe_step_stops_at_first_candidate():
    old = route._graph
    route._graph = _fake_graph
    try:
        seq = route.probe_step("A", "D")
    finally:
        route._graph = old
    assert seq == [("north", "B"), ("north", "C")], seq


def test_probe_step_uses_full_path_without_candidate():
    old = route._graph
    route._graph = _fake_graph
    try:
        seq = route.probe_step("A", "B")
    finally:
        route._graph = old
    assert seq == [("north", "B")], seq


def test_probe_step_empty_when_unreachable():
    old = route._graph
    route._graph = _fake_graph
    try:
        seq = route.probe_step("A", "X")
    finally:
        route._graph = old
    assert seq == [], seq


if __name__ == "__main__":
    test_probe_step_stops_at_first_candidate()
    test_probe_step_uses_full_path_without_candidate()
    test_probe_step_empty_when_unreachable()
    print("route probe tests ok")
