"""P1.2：共享解析原语只能有一份实现；背包不能被谣言污染。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

RAW = """【谣言】某人: 听说渡远(bedazzle)在百晓生任务中获得一颗风☆精金!
┌──────────────────────────────────────┐
│你共携带三十五件器物，负重约三十六斤，接近二成。                            │
├─────────────────[财  宝]─────────────────┤
│白银×53                 铜板×90                                           │
├─────────────────[食  物]─────────────────┤
│野果(Ye guo)×2          烤鸡腿(Bone)             烤鸡腿(Jitui)×3          │
│烧刀子(Shaodaozi)        葫芦(Hulu)×23                                     │
└─────────────────────────────北大侠客行────┘

> """


def test_inventory_single_source():
    from aqi.body import parse as bp
    from aqi2.observe import parsers as p2
    a = bp.inventory(RAW)
    b = p2.inventory(RAW)
    assert a == b["inventory"] == ["Ye guo", "Bone", "Jitui", "Shaodaozi", "Hulu"], (a, b)
    assert "bedazzle" not in a


def test_inventory_detail_fields():
    from aqi.body import parse as bp
    d = bp.inventory_detail(RAW)
    assert d["inventory"] == ["Ye guo", "Bone", "Jitui", "Shaodaozi", "Hulu"]
    assert "白银×53" in d.get("wealth", "")
    assert "三十五件器物" in d.get("carry", "")


if __name__ == "__main__":
    test_inventory_single_source()
    test_inventory_detail_fields()
    print("inventory parity tests ok")
