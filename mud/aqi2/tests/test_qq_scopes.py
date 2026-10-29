"""P5：任意新群/私聊第一次事件自动注册 active，不依赖群号清单。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_scopes
from aqi.core import runtime


def _isolate():
    old_l, old_s = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    return mem, (old_l, old_s)


def test_new_group_active():
    mem, old = _isolate()
    try:
        s = qq_scopes.ensure("qq:group:999999", kind="group", title="任意新群")
        assert s["state"] == "active"
        assert s["kind"] == "group"
        assert s["first_seen"] > 0
        assert "qq:group:999999" in mem["qq_scopes"]
    finally:
        runtime.load, runtime.save = old


def test_new_private_active():
    mem, old = _isolate()
    try:
        s = qq_scopes.ensure("qq:private:123456", kind="private")
        assert s["state"] == "active"
        assert s["kind"] == "private"
    finally:
        runtime.load, runtime.save = old


def test_ensure_is_idempotent_and_does_not_need_title():
    mem, old = _isolate()
    try:
        a = qq_scopes.ensure("qq:group:999999", kind="group")
        b = qq_scopes.ensure("qq:group:999999", kind="group", title="后到群名")
        assert a["first_seen"] == b["first_seen"]
        assert b["title"] == "后到群名"
        assert b["state"] == "active"
    finally:
        runtime.load, runtime.save = old




def test_new_group_policy_is_active_not_observe():
    from aqi.social import qq_policy
    old_l, old_s = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    old_rt = qq_policy.runtime
    qq_policy.runtime = type("R", (), {"load": staticmethod(lambda k, d=None: mem.get(k, d)),
                                       "save": staticmethod(lambda k, v: mem.__setitem__(k, v))})
    try:
        p = qq_policy.policy("999999")
        assert p["mode"] == "normal", p
        ok, why = qq_policy.allow("999999", proactive=True)
        assert ok is True and why == "", (ok, why)
    finally:
        qq_policy.runtime = old_rt
        runtime.load, runtime.save = old_l, old_s




def test_ensure_for_event_without_text():
    mem, old = _isolate()
    try:
        g = qq_scopes.ensure_for_event("987654321", private=False, peer_id="1234567890")
        assert g["key"] == "qq:group:987654321" and g["state"] == "active"
        p = qq_scopes.ensure_for_event("", private=True, peer_id="123456")
        assert p["key"] == "qq:private:123456" and p["state"] == "active"
        assert p["kind"] == "private"
    finally:
        runtime.load, runtime.save = old


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("qq scopes tests ok")
