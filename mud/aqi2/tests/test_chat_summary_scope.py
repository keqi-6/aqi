"""P4-C2：chat_summary 必须按会话 key 分桶，不能按 uid 混群/私聊。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import chat_summary as C
from aqi.core import runtime


def test_same_uid_two_keys_have_separate_buffers():
    old_l, old_s = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        C.add("u1", "柯祁", "群里的消息", key="qq:group:1")
        C.add("u1", "柯祁", "私聊的消息", key="qq:private:u1")
        b = mem["chat_buffer"]
        assert set(b) == {"qq:group:1", "qq:private:u1"}, b
        assert b["qq:group:1"]["lines"][-1] == "群里的消息"
        assert b["qq:private:u1"]["lines"][-1] == "私聊的消息"
    finally:
        runtime.load, runtime.save = old_l, old_s


def test_get_with_key_does_not_fall_back_to_global_people():
    old_l, old_s = runtime.load, runtime.save
    from aqi.social import people
    old_ps = people.summary
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    people.summary = lambda uid: "OLD GLOBAL PRIVATE"
    try:
        C.add("u1", "柯祁", "私聊", key="qq:private:u1")
        assert C.get("u1", "qq:private:u1") == ""
        assert C.get("u1", "qq:group:1") == ""
    finally:
        runtime.load, runtime.save = old_l, old_s
        people.summary = old_ps


def test_legacy_add_still_works():
    old_l, old_s = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        C.add("1", "柯祁", "我考完试了")
        assert "legacy:1" in mem["chat_buffer"]
        assert C.get("1") == ""
    finally:
        runtime.load, runtime.save = old_l, old_s


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("chat summary scope tests ok")
