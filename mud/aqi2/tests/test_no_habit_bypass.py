"""P3-B：habits 只能作为倾向，不得在 turn/LLM 前直接执行。"""
import inspect, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import brain


def test_decide_has_no_direct_habit_execution():
    src = inspect.getsource(brain._decide)
    assert "habits_runner import fast" not in src
    assert "habits_runner import slow" not in src
    assert 'world["habit"]' in src
    assert "turn.take" in src or "_take_turn" in src


if __name__ == "__main__":
    test_decide_has_no_direct_habit_execution()
    print("no habit bypass tests ok")
