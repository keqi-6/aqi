"""ATT1：全来源注意力 top-k；私聊不进 MUD，闲聊不生成动作。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import attention


def _e(i, text="", channel="qq:group", addressed=False, private=False, ts=1000):
    return {"id": i, "text": text, "channel": channel, "addressed": addressed,
            "visibility": "private" if private else "public", "ts": ts, "kind": "in"}


def test_private_excluded_from_mud():
    evs = [_e("p", "私聊", private=True, addressed=True),
           _e("g", "群里点名", addressed=True)]
    sel = attention.select_events(evs, current="mud", k=3, now=1000)
    ids = [x["id"] for x in sel]
    assert "p" not in ids and "g" in ids, ids


def test_addressed_ranks_above_chatter():
    evs = [_e("c", "闲聊"), _e("a", "点名", addressed=True)]
    sel = attention.select_events(evs, current="mud", k=2, now=1000)
    assert sel[0]["id"] == "a", sel


def test_candidates_only_addressed_qq():
    st = {"hp_num": {"water": 200, "food": 200}}
    cands = attention.candidates(st, {}, [_e("c", "闲聊"), _e("a", "点名", addressed=True)])
    names = [c[0] for c in cands]
    assert names.count("回应聊天") == 1, names


if __name__ == "__main__":
    test_private_excluded_from_mud()
    test_addressed_ranks_above_chatter()
    test_candidates_only_addressed_qq()
    print("attention tests ok")
