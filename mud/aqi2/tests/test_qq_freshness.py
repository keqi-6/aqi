"""M20f：位置新鲜度用 available，水食新鲜度用 fresh/stale，不能互相冒充。

真实现场（2026-10-30 16:35）：
- last_state.look_age=0s、look_ok=true、hp_throttled=true；
- body_view: available=true, fresh=false, source=stale；
- QQ selfview_brief 却追加“位置已旧”，插件还会说“没有当前观测”。

参考：generative_agents scratch.py 当前字段、Voyager action.py 每轮 Position/Health
分开、uvicorn server.py started/should_exit 分开。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_context


def _view(available=True, fresh=False, stale=True):
    return {"body": {"location": "未明谷", "water": 74, "food": 105,
                     "available": available, "fresh": fresh, "stale": stale}}


def test_available_scene_with_stale_body_keeps_location():
    s = qq_context.selfview_brief(_view(available=True, fresh=False, stale=True), {})
    assert "在未明谷" in s, s
    assert "位置已旧" not in s, s
    assert "水食已旧" in s, s


def test_unavailable_scene_marks_location_stale():
    s = qq_context.selfview_brief(_view(available=False, fresh=False, stale=True), {})
    assert "在未明谷" in s, s
    assert "位置已旧" in s, s


if __name__ == "__main__":
    test_available_scene_with_stale_body_keeps_location()
    test_unavailable_scene_marks_location_stale()
    print("qq freshness tests ok")
