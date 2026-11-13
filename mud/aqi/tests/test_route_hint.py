"""NPC 口述路线只是“听说”，不能自动变成她在走的指引。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-rh-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-rh-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import guidance


def test_route_is_parsed_as_hint_not_started():
    from aqi.mind import understand
    old = understand.parse
    understand.parse = lambda kind, text, state=None, world=None, timeout=15: {
        "steps": [{"dir": "south", "to": "桥头"}], "target": "药铺", "confidence": 0.6}
    w = {}
    try:
        h = guidance.parse_hint("往南走到桥头，再往东就是药铺。", {}, w)
    finally:
        understand.parse = old
    assert h and h.get("steps"), h
    assert not guidance.active(w), "听说路线不能自动变成执行中的指引"


def test_action_runner_never_autostarts_guidance():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "aqi", "game", "action_runner.py")
    src = open(p, encoding="utf-8").read()
    assert "learn_from_answer" not in src
    assert "route_hint" in src


if __name__ == "__main__":
    test_route_is_parsed_as_hint_not_started()
    test_action_runner_never_autostarts_guidance()
    print("route hint tests ok")
