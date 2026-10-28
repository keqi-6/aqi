"""jq：状态行不能覆盖真正的任务行。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.observe import parse


def test_status_line_not_task():
    raw = "你渴得眼冒金星，全身无力。\n到票号把钱都给取出来\n> "
    p = parse("jq", raw).parsed
    assert p.get("task") == "到票号把钱都给取出来", p
    assert p.get("lines") == ["你渴得眼冒金星，全身无力。", "到票号把钱都给取出来"]


def test_reward_and_next_task():
    raw = ("干的不错，你被奖励了二十点经验，五百点潜能！\n"
           "取了钱，赶紧去药铺买药疗伤吧。\n"
           "你可以用jobquery命令了解你现在应该做些什么。\n"
           "去药铺买药(buy yao)把身上的伤完全治好\n> ")
    p = parse("jq", raw).parsed
    assert p.get("task") == "去药铺买药(buy yao)把身上的伤完全治好", p


def test_noise_and_task():
    raw = "【谣言】某人: x\n【北侠QQ群】a: b\n去尚武堂找武师拜师\n> "
    assert parse("jq", raw).parsed.get("task") == "去尚武堂找武师拜师"


if __name__ == "__main__":
    test_status_line_not_task(); test_reward_and_next_task(); test_noise_and_task()
    print("task parse tests ok")
