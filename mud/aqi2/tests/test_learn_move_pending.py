"""P0-1：延迟移动（climb 有 busy/8 秒 call_out）要等下一轮观测到位置变化再落边。

真实来源：pkuxkx d/newbie_lxsz/huanpo.c:35-75（climb down|path，start_busy(6)，
call_out(climb_finish,8) 才 move 到未明谷）；/tmp/tt/newbie.tin:374（climb down 后
#delay {10} 才继续）。本回合 look 仍显示缓坡，旧 learn_move 因此永远记不上这条边。
"""
import os, sys, tempfile, time

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-move-pending-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-move-pending-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.world import map as wm
from aqi.mind import worldmap as wm2
from aqi.game import learning


def _map():
    return {"rooms": {"缓坡": {"exits": ["north"]}, "未明谷": {"exits": ["east"]}},
            "edges": {}, "blocked": {}, "edge_meta": {}}


def _patch(m):
    old = (wm.load, wm.save, wm2.load, wm2.save)
    wm.load, wm.save = lambda: m, lambda x: None
    wm2.load, wm2.save = lambda: m, lambda x: None
    return old


def test_delayed_climb_records_pending_not_edge():
    """本回合 climb path 后 look 仍在缓坡：不能凭猜测记边，只能记 pending。"""
    m = _map()
    old = _patch(m)
    try:
        world = {}
        learning.learn_move(world, {"location": "缓坡"}, {"location": "缓坡"}, ["climb path"])
        assert "缓坡|climb path" not in m["edges"], "没有观测到到达，不许写边"
        pend = world.get("pending_move") or {}
        assert pend.get("from") == "缓坡" and pend.get("cmd") == "climb path", pend
    finally:
        wm.load, wm.save, wm2.load, wm2.save = old


def test_pending_consumed_when_next_observation_moves():
    """下一轮观测到 缓坡→未明谷：用 pending 里的真实命令补边。"""
    m = _map()
    old = _patch(m)
    try:
        world = {"pending_move": {"from": "缓坡", "cmd": "climb path", "ts": time.time()}}
        learning.learn_move(world, {"location": "未明谷"}, {"location": "未明谷"}, [])
        assert m["edges"].get("缓坡|climb path") == "未明谷"
        assert "pending_move" not in world, "消费后要清掉，避免下一轮重复记"
        assert "未明谷|up" not in m["edges"], "特殊命令不猜反向边"
    finally:
        wm.load, wm.save, wm2.load, wm2.save = old


def test_pending_expires_without_moving():
    m = _map()
    old = _patch(m)
    try:
        world = {"pending_move": {"from": "缓坡", "cmd": "climb path",
                                  "ts": time.time() - learning.MOVE_PENDING_TTL - 5}}
        learning.learn_move(world, {"location": "缓坡"}, {"location": "缓坡"}, [])
        assert "缓坡|climb path" not in m["edges"]
        assert "pending_move" not in world
    finally:
        wm.load, wm.save, wm2.load, wm2.save = old


def test_non_move_does_not_create_pending():
    m = _map()
    old = _patch(m)
    try:
        world = {}
        learning.learn_move(world, {"location": "缓坡"}, {"location": "缓坡"}, ["look"])
        assert "pending_move" not in world
    finally:
        wm.load, wm.save, wm2.load, wm2.save = old


if __name__ == "__main__":
    test_delayed_climb_records_pending_not_edge()
    test_pending_consumed_when_next_observation_moves()
    test_pending_expires_without_moving()
    test_non_move_does_not_create_pending()
    print("learn_move pending tests ok")
