"""TAG1：QQ 事件在入口就带 channel/group_id/visibility，不靠文本猜。"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import bus


def test_qq_tags_group_and_private():
    g = bus.qq_tags("123", private=False, addressed=True)
    assert g["channel"] == "qq:group"
    assert g["group_id"] == "123"
    assert g["visibility"] == "public"
    assert g["addressed"] is True
    p = bus.qq_tags("", private=True, addressed=False)
    assert p["channel"] == "qq:private"
    assert p["visibility"] == "private"
    assert "group_id" not in p or not p["group_id"]


def test_qq_out_tags_target():
    g = bus.qq_out_tags("123", private=False)
    assert g["target"] == "qq:group" and g["channel"] == "qq:group"
    p = bus.qq_out_tags("", private=True)
    assert p["target"] == "qq:private" and p["visibility"] == "private"


def test_push_preserves_tags():
    old = bus.BUS
    p = tempfile.mktemp()
    bus.BUS = p
    try:
        bus.push("qq", "in", "hello", "u1", **bus.qq_tags("123", False, True))
        rows = [json.loads(x) for x in open(p, encoding="utf-8")]
        r = rows[-1]
        assert r["source"] == "qq" and r["channel"] == "qq:group"
        assert r["group_id"] == "123" and r["visibility"] == "public"
    finally:
        bus.BUS = old
        try: os.unlink(p)
        except OSError: pass


if __name__ == "__main__":
    test_qq_tags_group_and_private()
    test_push_preserves_tags()
    print("event tag tests ok")
