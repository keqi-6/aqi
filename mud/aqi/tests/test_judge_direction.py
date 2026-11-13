"""R1/M19c: 动作成败必须有方向/证据，不能“任意 delta=成功”。

fill 成功只认行首协议回显“你将葫芦装满清水”，不认身体 water/food delta；
drink/eat 仍只认对应字段的上升。
一手：pkuxkx feature/liquid.c do_fill 只改容器，不改玩家水/食；
do_drink 明确 me->add("water", 30)。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.game.result import judge


def _st(water=100, food=100, loc="A"):
    return {"location": loc, "water": water, "food": food,
            "hp_num": {"water": water, "food": food}}


def test_fill_succeeds_from_protocol_not_body_decay():
    a = _st(water=66, food=304)
    b = _st(water=64, food=303)
    r = judge("fill hulu", a, b, "你将葫芦装满清水。\n> ")
    assert r.ok is True and r.known is True, r


def test_fill_success_is_raw_not_body_water_rise():
    # 身体涨水但 raw 不是协议成功：仍 unknown，不能拿 delta 领功
    a = _st(water=66, food=304)
    b = _st(water=96, food=304)
    r = judge("fill hulu", a, b, "你晃了晃葫芦。\n> ")
    assert r.ok is False and r.known is False, r


def test_drink_requires_water_up():
    down = _st(water=90)
    r = judge("drink hulu", _st(water=100), down, "你拿起葫芦咕噜噜地喝了几口清水。\n> ")
    assert r.ok is False and r.known is False, r
    up = _st(water=130)
    assert judge("drink hulu", _st(water=100), up, "你拿起葫芦咕噜噜地喝了几口清水。\n> ").ok


def test_eat_requires_food_up():
    down = _st(food=90)
    r = judge("eat ye guo", _st(food=100), down, "你拿起野果咬了几口。\n> ")
    assert r.ok is False and r.known is False, r
    up = _st(food=140)
    assert judge("eat ye guo", _st(food=100), up, "你拿起野果咬了几口。\n> ").ok


def test_drink_with_water_up_but_food_down_is_still_ok():
    a = _st(water=100, food=100)
    b = _st(water=130, food=99)
    r = judge("drink hulu", a, b, "你拿起葫芦咕噜噜地喝了几口清水。\n> ")
    assert r.ok is True and r.known is True, r


if __name__ == "__main__":
    test_fill_succeeds_from_protocol_not_body_decay()
    test_fill_success_is_raw_not_body_water_rise()
    test_drink_requires_water_up()
    test_eat_requires_food_up()
    test_drink_with_water_up_but_food_down_is_still_ok()
    print("judge direction tests ok")
