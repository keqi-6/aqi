"""Batch A1.3a：把当前 look 绑定到已存在的 room_key。

只做纯绑定：不写 map/不调 MUD；同名候选靠 desc/exits 事实匹配，
匹配不到才用 LLM（可注入 fake）。最终身份仍是 LLM 的 key，程序只验证。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import worldmap

MAP = {
    "rooms": {
        "集镇小道1": {"name": "集镇小道", "desc": "你到了一行不宽的道路，柳树越来越密。",
                       "exits": ["north", "east", "south", "west"]},
        "集镇小道2": {"name": "集镇小道", "desc": "这是个并不繁荣，却显得极为安详的小镇。",
                       "exits": ["south", "north", "northeast", "southeast", "west"]},
        "尚武堂": {"name": "尚武堂", "desc": "", "exits": ["north", "south"]},
    },
    "edges": {},
}


def test_unique_room_binds_directly():
    st = {"location": "尚武堂", "desc": "", "exits": ["north", "south"]}
    got = worldmap.bind_room(st, map_data=MAP)
    assert got["location"] == "尚武堂", got
    assert got["room_key"] == "尚武堂", got


def test_duplicate_room_matches_desc_and_exits():
    st = {"location": "集镇小道", "desc": "这是个并不繁荣，却显得极为安详的小镇。",
          "exits": ["south", "north", "northeast", "southeast", "west"]}
    got = worldmap.bind_room(st, map_data=MAP)
    assert got["location"] == "集镇小道2", got
    assert got["room_name"] == "集镇小道", got


def test_duplicate_room_other_desc():
    st = {"location": "集镇小道", "desc": "你到了一行不宽的道路，柳树越来越密。",
          "exits": ["north", "east", "south", "west"]}
    got = worldmap.bind_room(st, map_data=MAP)
    assert got["location"] == "集镇小道1", got


def test_ambiguous_without_llm_is_marked_not_guessed():
    st = {"location": "集镇小道", "desc": "看不出来", "exits": ["north"]}
    got = worldmap.bind_room(st, map_data=MAP)
    assert got["location"] == "集镇小道", got
    assert got["room_ambiguous"] is True, got


def test_ambiguous_llm_key_must_be_known_candidate():
    old = worldmap.observe_room
    worldmap.observe_room = lambda raw, look, known=None, llm=None: [
        {"name": "集镇小道", "key": "集镇小道2", "evidence": "x"},
    ]
    try:
        st = {"location": "集镇小道", "desc": "看不出来", "exits": ["north"]}
        got = worldmap.bind_room(st, map_data=MAP, localmap_raw="map")
        assert got["location"] == "集镇小道2", got
    finally:
        worldmap.observe_room = old


def test_llm_unknown_key_is_rejected():
    old = worldmap.observe_room
    worldmap.observe_room = lambda raw, look, known=None, llm=None: [
        {"name": "集镇小道", "key": "集镇小道9", "evidence": "x"},
    ]
    try:
        st = {"location": "集镇小道", "desc": "看不出来", "exits": ["north"]}
        got = worldmap.bind_room(st, map_data=MAP, localmap_raw="map")
        assert got["location"] == "集镇小道", got
        assert got["room_ambiguous"] is True, got
    finally:
        worldmap.observe_room = old


if __name__ == "__main__":
    test_unique_room_binds_directly()
    test_duplicate_room_matches_desc_and_exits()
    test_duplicate_room_other_desc()
    test_ambiguous_without_llm_is_marked_not_guessed()
    test_ambiguous_llm_key_must_be_known_candidate()
    test_llm_unknown_key_is_rejected()
    print("room binding tests ok")
