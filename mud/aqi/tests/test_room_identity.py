"""Batch A1.2：房间身份由 LLM 读 raw 判断；程序只做证据/键校验。

不调用真实模型：注入 fake llm，验证契约本身。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import worldmap

RAW = """              尚武堂1          女浴室4
西厢房──── 柳秀山庄正厅2────东厢房
       铁匠铺8─集镇小道─杂货铺9
[扬州]──杏子林──集镇小道
               │
              酒铺11
"""

LOOK = {"room": "集镇小道",
        "desc": "这是个并不繁荣，却显得极为安详的小镇。东南边酒铺的喧闹声时时传来。",
        "exits": ["south", "north", "northeast", "southeast", "west"]}


def _fake(payload):
    def ask(system, user, **kw):
        assert "localmap" in user, user[:80]
        return payload
    return ask


def test_llm_proposes_two_keys_with_evidence():
    payload = ('{"rooms":['
               '{"name":"集镇小道","key":"集镇小道1",'
               '"evidence":"铁匠铺8─集镇小道─杂货铺9",'
               '"desc_marker":"西边打铁声","exits":["north","east","south","west"]},'
               '{"name":"集镇小道","key":"集镇小道2",'
               '"evidence":"[扬州]──杏子林──集镇小道",'
               '"desc_marker":"东南边酒铺","exits":["south","north","northeast","southeast","west"]}'
               ']}')
    got = worldmap.observe_room(RAW, LOOK, llm=_fake(payload))
    assert [x["key"] for x in got] == ["集镇小道1", "集镇小道2"], got
    assert got[0]["evidence"] == "铁匠铺8─集镇小道─杂货铺9", got


def test_llm_evidence_must_exist_in_raw_or_look():
    payload = ('{"rooms":[{"name":"集镇小道","key":"集镇小道1",'
               '"evidence":"集镇小道在药铺南边","exits":[]}]}')
    assert worldmap.observe_room(RAW, LOOK, llm=_fake(payload)) == []


def test_llm_key_must_not_conflict_with_known():
    payload = ('{"rooms":[{"name":"集镇小道","key":"尚武堂",'
               '"evidence":"铁匠铺8─集镇小道─杂货铺9","exits":[]}]}')
    got = worldmap.observe_room(RAW, LOOK, known={"尚武堂": "尚武堂"}, llm=_fake(payload))
    assert got == [], got


def test_weak_evidence_is_rejected():
    payload = ('{"rooms":[{"name":"集镇小道","key":"集镇小道1",'
               '"evidence":"集镇小道","exits":[]}]}')
    assert worldmap.observe_room(RAW, LOOK, llm=_fake(payload)) == []


def test_overlong_adjacency_key_is_rejected():
    payload = ('{"rooms":[{"name":"集镇小道",'
               '"key":"集镇小道@柳秀山庄正厅2-当铺6-票号7-铁匠铺8-杂货铺9-药铺10",'
               '"evidence":"铁匠铺8─集镇小道─杂货铺9","exits":[]}]}')
    assert worldmap.observe_room(RAW, LOOK, llm=_fake(payload)) == []


def test_single_row_for_duplicate_name_is_unknown():
    payload = ('{"rooms":[{"name":"集镇小道","key":"集镇小道1",'
               '"evidence":"铁匠铺8─集镇小道─杂货铺9","exits":[]}]}')
    assert worldmap.observe_room(RAW, LOOK, llm=_fake(payload)) == []


def test_unique_room_one_row_is_accepted():
    look = {"room": "尚武堂", "desc": "", "exits": ["south", "north"]}
    payload = ('{"rooms":[{"name":"尚武堂","key":"尚武堂",'
               '"evidence":"尚武堂1          女浴室4","exits":["north","south"]}]}')
    got = worldmap.observe_room(RAW, look, llm=_fake(payload))
    assert [x["key"] for x in got] == ["尚武堂"], got


def test_llm_failure_is_unknown_not_fabricated():
    def bad(system, user, **kw):
        raise RuntimeError("no model")
    assert worldmap.observe_room(RAW, LOOK, llm=bad) == []


if __name__ == "__main__":
    test_llm_proposes_two_keys_with_evidence()
    test_llm_evidence_must_exist_in_raw_or_look()
    test_llm_key_must_not_conflict_with_known()
    test_weak_evidence_is_rejected()
    test_overlong_adjacency_key_is_rejected()
    test_single_row_for_duplicate_name_is_unknown()
    test_unique_room_one_row_is_accepted()
    test_llm_failure_is_unknown_not_fabricated()
    print("room identity tests ok")
