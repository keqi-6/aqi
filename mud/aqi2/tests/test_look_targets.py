"""look 目标解析：NPC 只能来自房间实体区，不能从聊天/物品里抓。"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.observe import parse

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "cli_capture.jsonl")


def fixture(cmd):
    for line in open(FIX, encoding="utf-8"):
        r = json.loads(line)
        if r["cmd"] == cmd:
            return r["raw"]
    return ""


def test_look_npcs_exclude_chat_and_items():
    o = parse("look", fixture("look"))
    assert "A shu" in (o.get("npcs") or [])
    assert "You kunyi" in (o.get("npcs") or [])
    assert "bed" not in (o.get("npcs") or [])
    assert "xinyipopo" not in (o.get("npcs") or [])


def test_look_items_from_desc_not_npc():
    raw = """【北侠QQ群】全真教-辛夷婆婆(xinyipopo): 谢谢
柳秀山庄正厅 - ★
    房中有一张小床(bed)，锦被玉枕都是崭新的。
    这里明显的出口有 east。

    柳秀山庄丫鬟 阿姝(A shu)
> """
    o = parse("look", raw)
    assert o.get("npcs") == ["A shu"], o
    assert "bed" in (o.get("items") or []), o


if __name__ == "__main__":
    test_look_npcs_exclude_chat_and_items()
    test_look_items_from_desc_not_npc()
    print("look target tests ok")
