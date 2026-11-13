"""P3 解析统一：body.parse 与 observe.parse 必须给出同一份房间实体。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body import parse as old
from aqi.observe import parse as new_parse

RAW = """【北侠QQ群】全真教-辛夷婆婆(xinyipopo): 谢谢
柳秀山庄正厅 - ★
    房中有一张小床(bed)，锦被玉枕都是崭新的。
    这里明显的出口有 east。

    柳秀山庄丫鬟 阿姝(A shu)
> """


def test_look_same_and_no_chat_player():
    a = old.look(RAW)
    b = new_parse("look", RAW).parsed
    assert a.get("npcs") == b.get("npcs") == ["A shu"], (a, b)
    assert "xinyipopo" not in (a.get("npcs") or [])
    assert "bed" in (a.get("items") or [])
    assert "bed" not in (a.get("npcs") or [])


def test_hp_same_fields():
    raw = "【食物】 42 / 300\n【饮水】 0 / 300\n【气血】 100 / 100\n【状态】 健康\n"
    a = old.hp(raw)
    b = new_parse("hp", raw).parsed
    for k in ("food", "water", "max_food", "max_water", "status_text"):
        assert a.get(k) == b.get(k), (k, a, b)


if __name__ == "__main__":
    test_look_same_and_no_chat_player(); test_hp_same_fields()
    print("parser unify tests ok")
