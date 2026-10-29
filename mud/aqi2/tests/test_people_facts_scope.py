"""P4-C3：人卡全局，facts 必须带 key/visibility。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import people
from aqi.core import runtime


def _isolate():
    old_l, old_s = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    return mem, (old_l, old_s)


def test_same_person_group_and_private_facts_are_scoped():
    mem, old = _isolate()
    try:
        people.add_fact("u1", "群里说过喜欢下雨", key="qq:group:1",
                        visibility="public", source="test")
        people.add_fact("u1", "私聊说过怕黑", key="qq:private:u1",
                        visibility="private", source="test")
        g = people.facts_for("u1", "qq:group:1")
        p = people.facts_for("u1", "qq:private:u1")
        assert any("喜欢下雨" in x for x in g) and not any("怕黑" in x for x in g), g
        assert any("怕黑" in x for x in p) and any("喜欢下雨" in x for x in p), p
    finally:
        runtime.load, runtime.save = old


def test_private_fact_never_in_group_even_with_public_flag_false():
    mem, old = _isolate()
    try:
        people.add_fact("u1", "私密", key="qq:private:u1", visibility="private")
        assert people.facts_for("u1", "qq:group:1") == []
    finally:
        runtime.load, runtime.save = old


def test_legacy_set_summary_still_readable():
    mem, old = _isolate()
    try:
        people.set_summary("1", "他最近在考试，关心阿栖")
        assert "考试" in people.summary("1")
    finally:
        runtime.load, runtime.save = old


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("people facts scope tests ok")
