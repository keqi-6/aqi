"""P0-1b：NPC 的回答不能直接变成水源地图事实。

真实来源：15:06 真机，药铺伙计回答“对不起，你问的事我实在没有印象”，
但 action_runner 的 ask 分支仍按 is_water 把药铺写进 place_learned.water，
导致导航把她留在镇内“找水”。水源的唯一硬证据是 fill 成功（liquid.c 只看
房间 resource/water）。
"""
import os, sys, tempfile, json

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-npc-hint-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-npc-hint-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.game import action_runner as ar
from aqi.world import places


def test_npc_water_answer_does_not_write_place():
    before = list(places.load().get("water") or [])
    world = {}
    ar._record_npc_hint(world, {"is_water": True, "place": "药铺",
                                "note": "对不起，你问的事我实在没有印象"}, "药铺")
    after = list(places.load().get("water") or [])
    assert after == before, (before, after)
    assert world["npc_water_hint"]["place"] == "药铺"


def test_npc_hint_keeps_place_empty_when_missing():
    world = {}
    ar._record_npc_hint(world, {"is_water": True, "place": ""}, "")
    assert world.get("npc_water_hint") is None


def test_npc_non_water_answer_ignored():
    world = {}
    ar._record_npc_hint(world, {"is_water": False, "place": "药铺"}, "药铺")
    assert world.get("npc_water_hint") is None


if __name__ == "__main__":
    test_npc_water_answer_does_not_write_place()
    test_npc_hint_keeps_place_empty_when_missing()
    test_npc_non_water_answer_ignored()
    print("npc water hint tests ok")
