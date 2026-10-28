"""PRIV1：事件要有 id/visibility，群回复不能引用私聊事件。"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import bus
from aqi.core.envelope import Envelope
from aqi.core.router import route


def test_push_assigns_id_and_private_refs():
    old = bus.BUS
    p = tempfile.mktemp()
    bus.BUS = p
    try:
        a = bus.push("qq", "in", "group", **bus.qq_tags("1", False, False))
        b = bus.push("qq", "in", "private", **bus.qq_tags("", True, False))
        assert a["id"] and b["id"] and a["id"] != b["id"]
        refs = bus.private_refs(3600)
        assert b["id"] in refs
        assert a["id"] not in refs
        rows = [json.loads(x) for x in open(p, encoding="utf-8")]
        assert rows[-1]["visibility"] == "private"
    finally:
        bus.BUS = old
        try: os.unlink(p)
        except OSError: pass


def test_group_reply_referencing_private_drops():
    e = Envelope(target="qq:group", kind="reply", text="在", responds_to=["p1"])
    r = route(e, "qq:group", private_refs={"p1"})
    assert not r["ok"] and r["action"] == "drop", r


if __name__ == "__main__":
    test_push_assigns_id_and_private_refs()
    test_group_reply_referencing_private_drops()
    print("private ref tests ok")
