"""T1：hp 协议节流与“旧值不当新值”。

服务端规则（ly19811105/pkuxkx-utf8@0eaf237 cmds/usr/hp.c:221-225）：
`time() - last_hp_time < 2` 时拒绝 hp；失败不推进 last_hp_time。
客户端必须：2 秒内不重发；限速时标记 hp_throttled；body_fresh 只为真
当本次 snapshot 真的解析到了 hp。
"""
import os, sys, tempfile, time
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-t1-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-t1-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body.body import Body
from aqi.mind import selfstate

LOOK = "柳秀山庄正厅 - ★\n    这里明显的出口有 east。\n> "
HP0 = "【食物】 42 / 300\n【饮水】 0 / 300\n【气血】 100 / 100\n【状态】 健康\n"
HP1 = "【食物】 42 / 300\n【饮水】 30 / 300\n【气血】 100 / 100\n【状态】 健康\n"
THROTTLE = "你用HP太频繁了，请尽量使用hpbrief命令，节约系统资源，谢谢。\n> "


class FakeBody(Body):
    def __init__(self, hp_raw=HP0):
        super().__init__()
        self.hp_raw = hp_raw
        self.calls = []
    def act(self, cmd, timeout=12, settle=0.0):
        cmd = (cmd or "").strip().lower()
        self.calls.append(cmd)
        if cmd.split()[0] in ("eat", "drink", "fill", "sleep"):
            self._hp_dirty = True
        if cmd == "look":
            raw = LOOK
        elif cmd == "hp":
            raw = self.hp_raw
        elif cmd == "i":
            raw = ""
        else:
            raw = "> "
        return {"cmd": cmd, "raw": raw, "ts": time.time()}


def test_throttle_is_not_fresh():
    b = FakeBody(THROTTLE)
    b._last_hp = {"food": 42, "water": 0, "max_food": 300, "max_water": 300}
    b._hp_at = time.time() - 300
    st = b.snapshot(full=True)
    assert st["hp_throttled"] is True, st
    assert st["body_fresh"] is False, st
    assert st["hp_at"] <= time.time() - 60, st
    view = selfstate.build_view({"last_state": st, "water_here": "柳秀山庄正厅"}, st)
    assert view["body"]["stale"] is True, view["body"]


def test_no_hp_within_two_seconds_after_action():
    b = FakeBody(HP0)
    st1 = b.snapshot(full=True)
    assert st1["body_fresh"] is True and st1["water"] == 0
    n = b.calls.count("hp")
    # 效果动作标脏，但 2 秒协议窗口内不得重发 hp
    b.act("drink hulu")
    st2 = b.snapshot(full=True)
    assert b.calls.count("hp") == n, "2 秒内重发了 hp"
    assert st2["body_fresh"] is False
    assert st2.get("hp_pending") is True
    assert st2["water"] == 0, "没有新观测却改了水值"
    # 协议窗口过后才允许再读
    b._last_hp_sent -= 3
    b.hp_raw = HP1
    st3 = b.snapshot(full=True)
    assert b.calls.count("hp") == n + 1
    assert st3["body_fresh"] is True and st3["water"] == 30


def test_selfstate_marks_throttled_or_pending_stale():
    from aqi.mind import selfstate
    now = time.time()
    st = {"location": "A", "hp_at": now - 300, "hp_throttled": True, "hp_pending": False}
    out = selfstate.tick({"last_state": st}, st)
    assert out["mud"]["水食旧"] is True, out["mud"]
    st2 = {"location": "A", "hp_at": now - 30, "hp_throttled": False, "hp_pending": True}
    out2 = selfstate.tick({"last_state": st2}, st2)
    assert out2["mud"]["水食旧"] is True, out2["mud"]


def test_throttle_backs_off_without_known_hp():
    b = FakeBody(THROTTLE)
    st1 = b.snapshot(full=True)
    assert st1["hp_throttled"] is True
    n = b.calls.count("hp")
    st2 = b.snapshot(full=True)
    assert b.calls.count("hp") == n, "限速后没有退避，立即重试"
    assert st2["body_fresh"] is False


if __name__ == "__main__":
    test_throttle_is_not_fresh()
    test_no_hp_within_two_seconds_after_action()
    test_throttle_backs_off_without_known_hp()
    test_selfstate_marks_throttled_or_pending_stale()
    print("body observation tests ok")
