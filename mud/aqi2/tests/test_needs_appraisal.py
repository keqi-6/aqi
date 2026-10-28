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
        learning.learn_appraisal({}, [], turn_ok=True, progress_ok=True)
        assert calls and all(d > 0 for _, d, _ in calls)
        calls.clear()
        learning.learn_appraisal({}, [], turn_ok=False, progress_ok=False)
        assert calls and any(s in ("panic", "fear") for s, _, _ in calls)
        calls.clear()
        learning.learn_appraisal({}, [], turn_ok=False, progress_ok=True)
        assert any(s in ("play", "seeking") for s, _, _ in calls)
    finally:
        affect.feel = old


if __name__ == "__main__":
    test_needs_in_decide_context(); test_appraisal_outcome_only()
    print("needs/appraisal tests ok")
