"""资源链不能写死地点；只能用感知/经历过的 places。"""
import os, sys, tempfile, json
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-chain-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-chain-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import places
from aqi.mind import chain


def test_water_uses_places_not_hardcoded():
    places.learn("water", "测试溪边", source="confirmed", conf=1.0,
                 extra={"how": "fill", "what": "溪水", "needs_money": False})
    w = {"last_state": {"location": "起点", "hp_num": {}, "inventory": []}}
    ms = chain.means("water", w)
    blob = json.dumps(ms, ensure_ascii=False)
    assert "测试溪边" in blob
    assert "未明谷" not in blob and "climb down" not in blob


def test_sleep_uses_places():
    places.learn("sleep", "测试客栈", source="suspect", conf=0.8)
    w = {"last_state": {"location": "起点", "hp_num": {}, "inventory": []}}
    ms = chain.means("sleep", w)
    assert "测试客栈" in json.dumps(ms, ensure_ascii=False)
    assert "柳秀山庄" not in json.dumps(ms, ensure_ascii=False)


if __name__ == "__main__":
    test_water_uses_places_not_hardcoded()
    test_sleep_uses_places()
    print("chain places tests ok")
