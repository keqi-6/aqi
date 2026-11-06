"""P3-3b：needs 进入决策上下文；appraisal 只按 outcome 影响情绪。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import mind
from aqi.game import learning


def test_needs_in_decide_context():
    seen = {}
    class Fake:
        @staticmethod
        def chat(messages, **kw):
            seen["user"] = messages[1]["content"]
            return '{"think":"看看","action":"idle"}'
    old = mind._llmcfg.chat
    mind._llmcfg.chat = Fake.chat
    try:
        st = {"location": "A", "hp_num": {"water": 0, "food": 0}, "exits": [], "screen": "",
              "inventory": [], "room_items": [], "npcs": []}
        w = {"needs": {"dominant": "生理", "weights": {"生理": 1.0}}}
        mind.decide(st, w, {"口渴": 1.0})
        import json
        ctx = json.loads(seen["user"])
        assert ctx.get("需求层级", {}).get("dominant") == "生理", ctx
    finally:
        mind._llmcfg.chat = old


def test_appraisal_outcome_only():
    calls = []
    from aqi.social import affect
    old = affect.feel
    affect.feel = lambda system, delta, why="": calls.append((system, delta, why))
    try:
        # AQI-LIFE-20261102：有逐条证据才能奖励，空结果不能充当成功。
        success = {"cmd": "north", "known": True, "ok": True}
        failure = {"cmd": "east", "known": True, "ok": False}
        learning.learn_appraisal({}, [success], turn_ok=True, progress_ok=True)
        assert calls and all(d > 0 for _, d, _ in calls)
        calls.clear()
        learning.learn_appraisal({}, [failure], turn_ok=False, progress_ok=False)
        assert calls and any(s in ("panic", "fear") for s, _, _ in calls)
        calls.clear()
        learning.learn_appraisal({}, [success, failure], turn_ok=False, progress_ok=True)
        assert any(s in ("play", "seeking") for s, _, _ in calls)
    finally:
        affect.feel = old


def test_fill_does_not_satisfy_body_water():
    """M19c：fill 成功只装满容器，不能把“口渴”当成已经满足。"""
    calls = []
    from aqi.mind import needs
    old = needs.satisfy
    needs.satisfy = lambda key, amount=0.6: calls.append((key, amount))
    try:
        learning.learn_action_effects(
            {}, {"hp_num": {}}, {"hp_num": {}}, True,
            ["fill hulu"], "你将葫芦装满清水。\n> ", progress_ok=True)
        assert not [x for x in calls if x[0] == "water"], calls
        calls.clear()
        learning.learn_action_effects(
            {}, {"hp_num": {}}, {"hp_num": {}}, True,
            ["drink hulu"], "你拿起葫芦咕噜噜地喝了几口清水。\n> ", progress_ok=True)
        assert any(x[0] == "water" for x in calls), calls
    finally:
        needs.satisfy = old


if __name__ == "__main__":
    test_needs_in_decide_context(); test_appraisal_outcome_only()
    test_fill_does_not_satisfy_body_water()
    print("needs/appraisal tests ok")
