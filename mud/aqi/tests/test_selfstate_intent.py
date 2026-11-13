"""QQ 侧能看到她正在做的事（当前意图），而不只是答应过什么。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-ssi-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-ssi-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
from aqi.mind import selfstate


def test_brief_shows_current_intent():
    runtime.save("selfstate", {"打算": {"目标": "去未明谷灌水", "下一步": "south"},
                               "焦点": "游戏：集镇小道", "mud": {}, "qq": ""})
    b = selfstate.brief("qq", "")
    assert "正在做" in b and "去未明谷灌水" in b, b


def test_brief_without_intent_has_no_line():
    runtime.save("selfstate", {"打算": None, "焦点": "游戏：集镇小道", "mud": {}, "qq": ""})
    b = selfstate.brief("qq", "")
    assert "正在做" not in b, b


if __name__ == "__main__":
    test_brief_shows_current_intent()
    test_brief_without_intent_has_no_line()
    print("selfstate intent tests ok")
