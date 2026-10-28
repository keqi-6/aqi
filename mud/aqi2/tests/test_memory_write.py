"""MEM2：动作情景按 known 逐条写；QQ 记忆带 group/visibility。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S


def _with_db(fn):
    old = S.DB
    fd, p = tempfile.mkstemp(prefix="aqi-mem2-", suffix=".db")
    os.close(fd); S.DB = p
    try: return fn()
    finally:
        S.DB = old
        try: os.unlink(p)
        except OSError: pass


def test_action_known_and_unknown():
    from aqi.memory import facade as M
    def go():
        a = M.remember_action("eat jitui", ok=True, known=True,
                              changes={"food": (0, 39)}, loc="正厅")
        b = M.remember_action("fill hulu", ok=False, known=False, loc="正厅")
        ga, gb = S.get(a), S.get(b)
        assert ga["meta"]["known"] is True and ga["meta"]["changes"]["food"] == [0, 39]
        assert "成功" in ga["text"]
        assert gb["meta"]["known"] is False and "未知" in gb["text"]
    _with_db(go)


def test_remember_results_writes_each():
    from aqi.game.events import remember_results
    def go():
        remember_results(None, [
            {"cmd": "north", "ok": True, "known": True, "changes": {"location": ("A", "B")}, "raw": "B"},
            {"cmd": "drink hulu", "ok": False, "known": False, "changes": {}, "raw": ""},
        ], loc="A")
        rows = S.recent("events", n=5)
        assert len(rows) == 2, rows
    _with_db(go)


def test_action_runner_keeps_known():
    from aqi.game.action_runner import run_commands
    def send(cmd): return "尚武堂\n> "
    def observe(full=None): return {"location": "尚武堂", "hp_num": {}, "inventory": []}, ""
    _, _, res = run_commands(["look"], {}, {}, send, observe)
    assert "known" in res[0], res[0]


def test_qq_event_tags():
    from aqi.memory import facade as M
    def go():
        i = M.remember_event("某人说：在吗", world="qq", source="qq:in",
                             meta={"group_id": "123", "visibility": "public", "who": "u1"})
        g = S.get(i)
        assert g["meta"]["group_id"] == "123"
        assert g["meta"]["visibility"] == "public"
    _with_db(go)


if __name__ == "__main__":
    test_action_known_and_unknown()
    test_remember_results_writes_each()
    test_action_runner_keeps_known()
    test_qq_event_tags()
    print("memory write tests ok")
