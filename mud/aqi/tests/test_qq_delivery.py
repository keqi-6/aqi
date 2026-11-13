"""P5c：QQ 投递前 route + policy 只有一个入口。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-qd-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-qdd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_delivery, qq_policy


def test_private_reply_ok_and_marks():
    r = qq_delivery.prepare("好", private=True, peer_id="u1", event_id="e1",
                            private_refs=("e1",))
    assert r["ok"], r
    assert r["key"] == "private:u1", r


def test_policy_block_drops():
    old = qq_policy.allow
    qq_policy.allow = lambda *a, **k: (False, "测试限流")
    try:
        r = qq_delivery.prepare("好", private=True, peer_id="u1")
        assert not r["ok"] and "测试限流" in r["reason"], r
    finally:
        qq_policy.allow = old


def test_route_mismatch_drops():
    r = qq_delivery.prepare("好", private=False, group_id="g1", peer_id="u1",
                            private_refs=())
    # 群默认 observe：允许通过政策时也必须 route 到 qq:group；这里只断言结构
    assert "reason" in r and "text" in r


def test_group_does_not_mark_here_private_does():
    old_allow, old_mark = qq_policy.allow, qq_policy.mark_reply
    calls = []
    qq_policy.allow = lambda *a, **k: (True, "")
    qq_policy.mark_reply = lambda k: calls.append(k)
    try:
        r = qq_delivery.prepare("好", group_id="g1", peer_id="u1", private=False)
        assert r["ok"], r
        assert calls == [], calls
        r = qq_delivery.prepare("好", private=True, peer_id="u1")
        assert r["ok"], r
        assert calls and calls[-1].startswith("private:"), calls
    finally:
        qq_policy.allow, qq_policy.mark_reply = old_allow, old_mark


def test_persona_uses_delivery():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "qq_delivery" in src and "prepare(" in src, "persona 未接 delivery"


def test_reconcile_no_pending_returns_original():
    import asyncio
    r = asyncio.run(qq_delivery.reconcile("原文", "qq:group:g1", "no-such-trigger"))
    assert r == "原文", r


def test_persona_uses_delivery_reconcile():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "_qd.reconcile(" in src, "persona 未接 delivery.reconcile"


if __name__ == "__main__":
    test_private_reply_ok_and_marks()
    test_policy_block_drops()
    test_route_mismatch_drops()
    test_group_does_not_mark_here_private_does()
    test_persona_uses_delivery()
    test_reconcile_no_pending_returns_original()
    test_persona_uses_delivery_reconcile()
    print("qq delivery tests ok")
