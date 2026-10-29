"""P1a：QQ Surface 时间线纯状态（无发送/无 LLM/无 host）。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-surface-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-surfaced-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_surface


def rec(i, key, text, *, vis="public", kind="in", who="u1", ts=None, addr=False, **kw):
    return dict(id=i, ts=float(ts if ts is not None else len(str(i))), kind=kind,
                who=who, text=text, conversation_key=key, visibility=vis,
                addressed=addr, **kw)


def test_group_and_private_are_isolated():
    s = qq_surface.QqSurface()
    assert s.observe(rec("g1", "qq:group:g1", "群消息"))
    assert s.observe(rec("p1", "qq:private:p1", "私聊消息", vis="private"))
    assert [m.text for m in s.snapshot("qq:group:g1")["messages"]] == ["群消息"]
    assert [m.text for m in s.snapshot("qq:private:p1")["messages"]] == ["私聊消息"]


def test_missing_visibility_or_key_is_rejected():
    s = qq_surface.QqSurface()
    assert not s.observe({"id": "x", "ts": 1, "kind": "in", "who": "u",
                          "text": "无标签", "conversation_key": "qq:group:g1"})
    assert not s.observe({"id": "y", "ts": 1, "kind": "in", "who": "u",
                          "text": "无 key", "visibility": "public"})
    assert not s.observe(rec("z", "qq:group:g1", "错配", vis="private"))
    assert not s.observe(rec("w", "qq:private:p1", "错配", vis="public"))


def test_unknown_visibility_or_key_is_rejected():
    s = qq_surface.QqSurface()
    assert not s.observe(rec("a", "qq:group:g1", "x", vis="secret"))
    assert not s.observe(rec("b", "wechat:group:g1", "x"))


def test_duplicate_id_ignored():
    s = qq_surface.QqSurface()
    assert s.observe(rec("same", "qq:group:g1", "第一次", ts=2))
    assert not s.observe(rec("same", "qq:group:g1", "第二次", ts=3))
    assert [m.text for m in s.snapshot("qq:group:g1")["messages"]] == ["第一次"]


def test_outbound_is_not_unread_and_mark_read_resets():
    s = qq_surface.QqSurface()
    s.observe(rec("i1", "qq:group:g1", "在吗", ts=1))
    s.observe(rec("o1", "qq:group:g1", "在", ts=2, kind="out", who="", from_me=True))
    s.observe(rec("i2", "qq:group:g1", "在干嘛", ts=3))
    assert s.snapshot("qq:group:g1")["unread"] == 2
    s.mark_read("qq:group:g1", "o1")
    assert s.snapshot("qq:group:g1")["unread"] == 1
    s.mark_read("qq:group:g1")
    assert s.snapshot("qq:group:g1")["unread"] == 0


def test_out_of_order_is_sorted_by_ts():
    s = qq_surface.QqSurface()
    s.observe(rec("b", "qq:group:g1", "后到", ts=20))
    s.observe(rec("a", "qq:group:g1", "先发", ts=10))
    assert [m.text for m in s.snapshot("qq:group:g1")["messages"]] == ["先发", "后到"]


def test_screen_limit_and_scroll_before():
    s = qq_surface.QqSurface()
    for i in range(1, 6):
        s.observe(rec(f"m{i}", "qq:group:g1", f"第{i}条", ts=i))
    assert [m.text for m in s.snapshot("qq:group:g1", n=2)["messages"]] == ["第4条", "第5条"]
    older = s.scroll("qq:group:g1", before_id="m4", n=2)
    assert [m.text for m in older] == ["第2条", "第3条"]


def test_capacity_trim_keeps_latest():
    s = qq_surface.QqSurface(capacity=3)
    for i in range(1, 6):
        s.observe(rec(f"m{i}", "qq:group:g1", f"第{i}条", ts=i))
    snap = s.snapshot("qq:group:g1")
    assert [m.text for m in snap["messages"]] == ["第3条", "第4条", "第5条"]
    assert snap["trimmed"] == 2


def test_text_does_not_infer_channel():
    s = qq_surface.QqSurface()
    s.observe(rec("g", "qq:group:g1", "私聊里说", ts=1))
    assert s.snapshot("qq:group:g1")["visibility"] == "public"
    assert s.snapshot("qq:private:p1") is None


def test_unknown_key_snapshot_is_none():
    s = qq_surface.QqSurface()
    assert s.snapshot("qq:group:none") is None


if __name__ == "__main__":
    test_group_and_private_are_isolated()
    test_missing_visibility_or_key_is_rejected()
    test_unknown_visibility_or_key_is_rejected()
    test_duplicate_id_ignored()
    test_outbound_is_not_unread_and_mark_read_resets()
    test_out_of_order_is_sorted_by_ts()
    test_screen_limit_and_scroll_before()
    test_capacity_trim_keeps_latest()
    test_text_does_not_infer_channel()
    test_unknown_key_snapshot_is_none()
    print("qq surface tests ok")
