"""P3-E：jq 每次真正读到提示要记一次 on_jq；完成/奖励已有回写。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-jq-"))
from aqi.game import refresh
from aqi.mind import jqexp, quest, understand


def test_refresh_quest_notes_jq():
    old_u, old_q, old_on, old_done = understand.parse, quest.parse, jqexp.on_jq, jqexp.on_done
    calls = []
    understand.parse = lambda kind, *a, **k: (
        {"has_task": True, "action": "look", "target": "x", "finished": False,
         "goal": "看看"} if kind == "jq" else None)
    quest.parse = lambda hint: {"has_task": True, "action": "look", "target": "x",
                                "finished": False, "name": "x", "goal": "看看"}
    jqexp.on_jq = lambda has: calls.append(bool(has))
    jqexp.on_done = lambda: calls.append("done")
    try:
        refresh.quest({"location": "A"}, {}, lambda: "帮武师看看铁匠铺")
        assert calls and calls[0] is True, calls
    finally:
        understand.parse, quest.parse, jqexp.on_jq, jqexp.on_done = old_u, old_q, old_on, old_done


if __name__ == "__main__":
    test_refresh_quest_notes_jq()
    print("jq delivery tests ok")
