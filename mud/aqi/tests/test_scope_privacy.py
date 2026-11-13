"""P3-D：群/私聊作用域必须来自事件标签，不用空串/默认群号。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-p3d-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-p3d-data-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
from aqi.social import qq_mind, group_memory, appraisal
from aqi.mind import selfstate


def _state():
    return {"location": "正厅", "hp_num": {"water": 100, "food": 100}}


def test_scope_helpers():
    assert qq_mind.scope("123", private=False) == "123"
    assert qq_mind.scope("", private=True, who="u1") == "private:u1"
    assert qq_mind.scope("", private=False) == ""


def test_private_not_in_group_summary():
    runtime.save("qq_mind", {})
    qq_mind.ingest("g1", "甲", "群里的公开消息")
    qq_mind.ingest("private:u1", "柯祁", "这是一条私聊")
    g = qq_mind.summary("g1")
    p = qq_mind.summary("private:u1")
    assert "私聊" not in g
    assert "私聊" in p
    assert qq_mind.summary("") == ""


def test_selfstate_no_default_group():
    out = selfstate.tick({"last_state": _state()}, _state())
    assert out.get("qq") == ""
    assert out.get("qq_key") == ""
    out2 = selfstate.tick({"last_state": _state()}, _state(), group="g1")
    assert "公开" in out2.get("qq", "")


def test_empty_group_is_noop():
    assert group_memory.recent_lines("") == []
    assert appraisal.check_group("") is None


if __name__ == "__main__":
    test_scope_helpers()
    test_private_not_in_group_summary()
    test_selfstate_no_default_group()
    test_empty_group_is_noop()
    print("scope privacy tests ok")
