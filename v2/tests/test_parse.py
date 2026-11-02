import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import parse

FIX = "/opt/qqbot/mud/aqi2/tests/fixtures/cli_capture.jsonl"
rows = {r["cmd"]: r["raw"] for r in (json.loads(l) for l in open(FIX, encoding="utf-8"))}


def test_look():
    f = parse.look(rows["look"])
    assert f.fields["room"] == "柳秀山庄正厅"
    assert set(f.fields["exits"]) == {"east", "north", "south", "west"}
    assert set(f.fields["npcs"]) == {"A shu", "You kunyi", "Qianjin"}
    assert "items" not in f.fields  # 这间房没有地面物品


def test_mixed_items_npcs():
    raw = """柳秀山庄正厅 - ★
    房中有一张小床(bed)，锦被玉枕都是崭新的。
    这里明显的出口有 east。

    二个野果(Ye guo)
    三个葫芦(Hulu)
    柳秀山庄丫鬟 阿姝(A shu)
> """
    f = parse.look(raw)
    assert set(f.fields["items"]) == {"Ye guo", "Hulu"}
    assert set(f.fields["npcs"]) == {"A shu"}


def test_hp_inventory():
    hp = parse.hp(rows["hp"]).fields
    assert hp["water"] == 0 and hp["food"] == 131
    assert hp["status_text"] == "健康、疲倦"
    inv = parse.inventory(rows["i"]).fields
    assert set(inv["inventory"]) == {"Ye guo", "Hulu"}
    assert inv["counts"]["Hulu"] == 23
    assert "二十七" in inv["carry"]


if __name__ == "__main__":
    test_look(); test_mixed_items_npcs(); test_hp_inventory()
    print("v2 parse tests ok")
