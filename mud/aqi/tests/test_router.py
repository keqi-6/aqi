"""ROUTE1：target 必须匹配当前频道；绝不跨频道投递。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core.envelope import Envelope
from aqi.core.router import route


def test_mud_action_on_mud_delivers():
    r = route(Envelope(target="mud", kind="action", text="north"), "mud")
    assert r["ok"] and r["action"] == "deliver", r


def test_mud_action_on_qq_drops():
    r = route(Envelope(target="mud", kind="action", text="north"), "qq:group")
    assert not r["ok"] and r["action"] == "drop", r
    assert "target" in r["reason"]


def test_qq_reply_on_group_delivers():
    r = route(Envelope(target="qq:group", kind="reply", text="在"), "qq:group")
    assert r["ok"] and r["action"] == "deliver", r


def test_qq_private_on_group_drops():
    r = route(Envelope(target="qq:private", kind="reply", text="在"), "qq:group")
    assert not r["ok"] and r["action"] == "drop", r


def test_private_ref_to_group_drops():
    e = Envelope(target="qq:group", kind="reply", text="在", responds_to=["p1"])
    r = route(e, "qq:group", private_refs={"p1"})
    assert not r["ok"] and r["action"] == "drop", r
    assert "private" in r["reason"]


if __name__ == "__main__":
    test_mud_action_on_mud_delivers()
    test_mud_action_on_qq_drops()
    test_qq_reply_on_group_delivers()
    test_qq_private_on_group_drops()
    test_private_ref_to_group_drops()
    print("router tests ok")
