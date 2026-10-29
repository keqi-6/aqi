"""R1：身体动作的效果在下一帧新鲜观测里确认。

现场：18:14/18:16 的 drink/eat 在当轮读不到新鲜 hp，judge 只能 unknown；
下一帧真机 hp 却已经涨了（水 0→26/48→76，食物 0→184）。
契约：
- 当轮没有 delta、且没有明确错误 → 记 pending，不写学习；
- 下一帧 body_fresh 且 body_at 比动作新，按字段 delta 确认；
- delta<=0 → 仍 unknown，不学习；
- 过期/断线 → 丢弃，不学习；
- 同字段只保留最新一条，避免重复学习。
"""
import os
import sys
import tempfile
import time

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r1-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r1-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.game.learning import (
    PENDING_CONFIRM,
    PENDING_CONFIRM_TTL,
    confirm_pending,
    queue_confirm,
)


def _st(water=0, food=0, fresh=False, at=None):
    return {
        "location": "未明谷",
        "water": water, "food": food,
        "hp_num": {"water": water, "max_water": 300, "food": food, "max_food": 300},
        "body_fresh": fresh,
        "body_at": time.time() if at is None else at,
        "observed_at": time.time(),
    }


def _before(water=0, food=0, at=None):
    st = _st(water, food, fresh=True, at=at)
    st["location"] = "未明谷"
    return st


def _acts(cmd):
    from aqi.core import store as S
    return [r for r in S.query("actions", cmd, k=10)
            if str(r.get("text") or "").startswith(cmd)]


def _reset():
    from aqi.core import store as S
    c = S._conn()
    c.execute("DELETE FROM docs WHERE ns='actions'")
    c.commit(); c.close()


def test_run_commands_marks_pending_when_body_not_fresh():
    _reset()
    from aqi.game.action_runner import run_commands

    calls = []

    def send(cmd):
        calls.append(cmd)
        return "你拿起葫芦咕噜噜地喝了几口清水。\n> "

    def observe(full=None):
        # 当轮没有新鲜 hp：仍是动作前的水 0
        return _st(water=0, fresh=False, at=time.time() - 1), ""

    world = {}
    before, allout, results = run_commands(["drink hulu"], _st(water=0), world, send, observe)
    assert results and results[0]["known"] is False, results
    assert results[0].get("pending") is True, results
    assert world.get(PENDING_CONFIRM, {}).get("water", {}).get("cmd") == "drink hulu", world


def test_turn_end_settle_observation_confirms():
    """回合末补一次真实观测：同一轮内确认，不等 10 分钟后的下一轮。"""
    _reset()
    from aqi.game.action_runner import run_commands
    calls = {"n": 0}

    def send(cmd):
        return "你拿起葫芦咕噜噜地喝了几口清水。\n> "

    def observe(full=None):
        calls["n"] += 1
        if calls["n"] == 1:
            return _st(water=0, fresh=False, at=time.time() - 1), ""
        return _st(water=30, fresh=True, at=time.time()), ""

    world = {}
    before, allout, results = run_commands(["drink hulu"], _st(water=0), world, send, observe)
    assert results[0]["ok"] is True and results[0]["known"] is True, results
    assert results[0]["pending"] is False, results
    assert results[0]["changes"]["water"] == (0, 30), results
    assert not world.get(PENDING_CONFIRM), world
    assert before["water"] == 30, before
    _rows = _acts("drink")
    assert len(_rows) == 1, _rows
    from aqi.core import store as S
    assert (S.get(_rows[0]["id"]).get("meta") or {}).get("ok") == 1, _rows


def test_later_command_does_not_steal_pending_delta():
    """18:30 真机：eat 的水食 delta 被后一条 fill 的 judge 抢走。

    eat 后 hp 还没刷新；fill 后刷新了，fill 的 judge 看到 food +100，
    于是 fill 被记成功、eat 仍是 pending。确认后必须把基线补上，
    后一条命令不能拿前一条的效果领功。
    """
    _reset()
    from aqi.game.action_runner import run_commands
    calls = {"n": 0}

    def send(cmd):
        if cmd.startswith("eat"):
            return "你拿起野果咬了几口。\n> "
        return "你将葫芦装满清水。\n> "

    def observe(full=None):
        calls["n"] += 1
        if calls["n"] == 1:
            return _st(food=213, fresh=False, at=time.time() - 1), ""
        return _st(food=313, fresh=True, at=time.time()), ""

    world = {}
    before, allout, results = run_commands(["eat ye guo", "fill hulu"],
                                           _st(food=213), world, send, observe)
    eat, fill = results[0], results[1]
    assert eat["ok"] is True and eat["known"] is True, results
    assert eat["changes"]["food"] == (213, 313), eat
    assert fill["ok"] is False and fill["known"] is False, fill
    assert "food" not in (fill.get("changes") or {}), fill
    assert not world.get(PENDING_CONFIRM), world
    assert len(_acts("eat")) == 1, _acts("eat")


def test_two_drinks_same_turn_only_latest_confirmed():
    _reset()
    from aqi.game.action_runner import run_commands
    calls = {"n": 0}

    def send(cmd):
        return "你拿起葫芦咕噜噜地喝了几口清水。\n> "

    def observe(full=None):
        calls["n"] += 1
        if calls["n"] <= 2:
            return _st(water=0, fresh=False, at=time.time() - 1), ""
        return _st(water=30, fresh=True, at=time.time()), ""

    world = {}
    before, allout, results = run_commands(["drink hulu", "drink hulu"],
                                           _st(water=0), world, send, observe)
    assert results[0]["pending"] is False and results[0]["known"] is False, results
    assert results[1]["ok"] is True and results[1]["known"] is True, results
    assert not world.get(PENDING_CONFIRM), world
    assert len(_acts("drink")) == 1, _acts("drink")


def test_next_fresh_observation_confirms_and_learns_once():
    _reset()
    world = {}
    t0 = time.time() - 10
    ent = queue_confirm(world, "drink hulu", _before(water=0, at=t0), now=t0)
    assert ent and ent["field"] == "water"

    fresh = _st(water=30, fresh=True, at=time.time())
    out = confirm_pending(world, fresh)
    assert len(out) == 1 and out[0]["ok"] is True, out
    assert out[0]["changes"]["water"] == (0, 30), out
    assert not world.get(PENDING_CONFIRM), world

    rows = _acts("drink")
    assert len(rows) == 1, rows
    from aqi.core import store as S
    assert (S.get(rows[0]["id"]).get("meta") or {}).get("ok") == 1, rows

    # 再确认一次不应重复学习
    again = confirm_pending(world, fresh)
    assert again == [], again
    assert len(_acts("drink")) == 1, _acts("drink")


def test_fresh_body_without_delta_stays_unknown():
    _reset()
    world = {}
    t0 = time.time() - 10
    queue_confirm(world, "eat ye guo", _before(food=0, at=t0), now=t0)
    fresh = _st(food=0, fresh=True, at=time.time())
    out = confirm_pending(world, fresh)
    assert out and out[0]["known"] is False, out
    assert not world.get(PENDING_CONFIRM), world
    assert _acts("eat") == [], _acts("eat")


def test_expired_pending_is_dropped():
    _reset()
    world = {}
    t0 = time.time() - PENDING_CONFIRM_TTL - 10
    queue_confirm(world, "drink hulu", _before(water=0, at=t0), now=t0)
    fresh = _st(water=30, fresh=True, at=time.time())
    out = confirm_pending(world, fresh)
    assert out == [], out
    assert not world.get(PENDING_CONFIRM), world
    assert _acts("drink") == [], _acts("drink")


def test_same_field_keeps_latest_pending():
    _reset()
    world = {}
    t0 = time.time() - 10
    queue_confirm(world, "drink hulu", _before(water=0, at=t0), now=t0)
    t1 = time.time() - 5
    queue_confirm(world, "drink hulu", _before(water=10, at=t1), now=t1)
    assert world[PENDING_CONFIRM]["water"]["value"] == 10, world

    out = confirm_pending(world, _st(water=40, fresh=True, at=time.time()))
    assert len(out) == 1 and out[0]["changes"]["water"] == (10, 40), out


if __name__ == "__main__":
    test_run_commands_marks_pending_when_body_not_fresh()
    test_later_command_does_not_steal_pending_delta()
    test_two_drinks_same_turn_only_latest_confirmed()
    test_turn_end_settle_observation_confirms()
    test_next_fresh_observation_confirms_and_learns_once()
    test_fresh_body_without_delta_stays_unknown()
    test_expired_pending_is_dropped()
    test_same_field_keeps_latest_pending()
    print("pending confirm tests ok")
