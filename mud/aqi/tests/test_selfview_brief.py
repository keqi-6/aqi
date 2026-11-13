"""P4b：SelfView 唯一简报；只读、空视图安全。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-svb-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-svbd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_context


def view():
    return {
        "body": {"location": "集镇小道", "water": 8, "food": 12, "hulu": "半",
                 "water_note": "此处有水源", "fresh": True},
        "mood": "平平的，想找点事做",
        "plans": {"goal": "买剑", "next": "去铁匠铺"},
        "social": {"summary": "群里在聊 token", "private": False, "group": "g1"},
        "focus": "游戏：集镇小道",
    }


def test_brief_has_body_mood_plan_social():
    s = qq_context.selfview_brief(view(), {"mud": {"任务": "买剑", "任务提示": "找武师"}})
    for x in ("【统一此刻】", "集镇小道", "水8", "食12", "平平的", "买剑", "群里在聊 token", "找武师", "当前事实以此为准"):
        assert x in s, (x, s)


def test_empty_view_is_empty():
    assert qq_context.selfview_brief({}, {}) == ""


def test_persona_has_selfview_flag_and_hook():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                     "plugins", "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "AQI_SELFVIEW" in src
    assert "selfview_brief" in src


def test_missing_fields_do_not_crash():
    s = qq_context.selfview_brief({"body": {"location": "某处"}}, {})
    assert "某处" in s and "【统一此刻】" in s


if __name__ == "__main__":
    test_brief_has_body_mood_plan_social()
    test_empty_view_is_empty()
    test_persona_has_selfview_flag_and_hook()
    test_missing_fields_do_not_crash()
    print("selfview brief tests ok")
