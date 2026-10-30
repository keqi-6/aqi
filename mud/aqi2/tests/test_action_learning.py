"""动作契约 + 学习：只学 known 的动作；unknown 不写失败。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi2.result import judge
from aqi2 import learn


def test_contract():
    a = {"location": "A", "water": 0}
    b = {"location": "B", "water": 0}
    c = {"location": "A", "water": 30}
    assert judge("look", a, a, "西厢房\n这里明显的出口有 north。").known is False
    assert judge("north", a, b, "正厅\n> ").ok and judge("north", a, b, "正厅\n> ").known
    assert judge("north", a, a, "你往北走。\n> ").known is False   # 没 look，不知道到哪
    assert judge("drink hulu", a, c, "你喝了几口清水。").ok
    assert judge("fill hulu", a, a, "这里没有地方可以装水。").known
    assert not judge("fill hulu", a, a, "这里没有地方可以装水。").ok
    # 协议固定回显：fill 成功只认精确原文；不是“装满/满了”泛词
    r_fill = judge("fill hulu", a, a, "你将葫芦装满清水。")
    assert r_fill.ok and r_fill.known, (r_fill.ok, r_fill.known)
    # 动作未完成仍是 unknown，不能被当成成功/失败
    r_busy = judge("fill hulu", a, a, "你上一个动作还没有完成。")
    assert not r_busy.ok and r_busy.known is False, (r_busy.ok, r_busy.known)
    assert judge("sleep", a, a, "你一觉醒来，精神抖擞。").known is False
    # 真机 raw：没有 hp delta 时 unknown，不是失败
    r = judge("eat jitui", a, a, "你拿起烤鸡腿咬了几口。\n> ")
    assert not r.ok and r.known is False, (r.ok, r.known)
    # 有真实 hp delta（0→39）才算成功
    e = {"location": "A", "water": 0, "food": 0, "hp_num": {"water": 0, "food": 0}}
    f = {"location": "A", "water": 0, "food": 39, "hp_num": {"water": 0, "food": 39}}
    assert judge("eat jitui", e, f, "你拿起烤鸡腿咬了几口。\n> ").ok
    # 与 brain 实际使用的 judge 必须是同一份契约
    from aqi.game.result import judge as brain_judge
    rb = brain_judge("eat jitui", a, a, "你拿起烤鸡腿咬了几口。\n> ")
    assert not rb.ok and rb.known is False


def test_learning_only_known():
    calls = []
    old_note, old_help = learn._actions.note, learn._actions.learn_help
    learn._actions.note = lambda *a, **k: calls.append(("note", a, k)) or "ok"
    learn._actions.learn_help = lambda *a, **k: calls.append(("help", a, k)) or "ok"
    try:
        a = {"location": "A", "water": 0}
        # 观察/移动 unknown：不写
        assert learn.record_action(judge("look", a, a, "西厢房\n> ")) is None
        assert learn.record_action(judge("north", a, a, "你往北走。\n> ")) is None
        # 只有 known 的动作写；这里用真实 location delta
        b = {"location": "B", "water": 0}
        assert learn.record_action(judge("north", a, b, "正厅\n> ")) == "ok"
        assert calls and calls[-1][0] == "note"
        assert learn.record_help("help drink", "drink <容器>：喝容器里的水。") == "ok"
        assert calls[-1][0] == "help"
    finally:
        learn._actions.note, learn._actions.learn_help = old_note, old_help


if __name__ == "__main__":
    test_contract(); test_learning_only_known()
    print("aqi2 action-learning tests ok")
