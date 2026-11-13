"""P5b：QQ 事件先归一，再给 MUD/心智同一个 view。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_event


def _row(**kw):
    r = {"id": "1", "ts": 100.0, "kind": "in", "who": "u1", "text": "在吗",
         "channel": "qq:group", "addressed": False}
    r.update(kw)
    return r


def test_normalize_defaults():
    e = qq_event.normalize(_row())
    assert e["visibility"] == "public", e
    assert e["addressed"] is False and e["commitment"] is False
    assert e["text"] == "在吗"


def test_private_not_in_mud():
    rows = [_row(visibility="private", channel="qq:private", text="私聊"),
            _row(id="2", text="群聊")]
    got = qq_event.heard(rows, current="mud")
    assert [x["text"] for x in got] == ["群聊"], got


def test_view_separates_addressed_and_known():
    rows = [_row(addressed=True, text="柯祁在吗"),
            _row(id="2", text="闲聊"),
            _row(id="3", visibility="private", channel="qq:private", text="私聊")]
    addr, known = qq_event.view(rows)
    assert any("柯祁" in x for x in addr), addr
    assert any("闲聊" in x for x in known), known
    assert all("私聊" not in x for x in addr + known)


if __name__ == "__main__":
    test_normalize_defaults()
    test_private_not_in_mud()
    test_view_separates_addressed_and_known()
    print("qq event tests ok")
