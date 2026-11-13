"""Batch A1：localmap 的数字键不能被程序丢掉；同名房不能被 setdefault 合并。

现场：15:07 live localmaps 有 13 个数字键（尚武堂1…树林13），
两个 `集镇小道` 都没有数字；当前 parse_localmap 把数字 strip 掉、按 name 去重，
结果只剩一个集镇小道、52 条混在一起的边。

本文件只测“几何候选层”：保留 label/key、同名候选分开；不做最终身份/不写生产。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world.map import parse_localmap, parse_localmap_identity

RAW = """              尚武堂1          女浴室4
西厢房──── 柳秀山庄正厅2────东厢房
               │
             当铺6──山庄大门──票号7
               │
       铁匠铺8─集镇小道─杂货铺9
               │
              药铺10
[扬州]──杏子林──集镇小道
               │
              酒铺11
               │
              缓坡
               │
       树林13─未明谷12─乱石阵
               │
           青石桥头
"""


def test_numeric_localmap_labels_are_preserved():
    p = parse_localmap_identity(RAW)
    rooms = p["rooms"]
    assert rooms["尚武堂"]["label"] == "尚武堂1", rooms["尚武堂"]
    assert rooms["尚武堂"]["local_key"] == "1", rooms["尚武堂"]
    assert rooms["柳秀山庄正厅"]["label"] == "柳秀山庄正厅2"
    assert rooms["铁匠铺"]["label"] == "铁匠铺8"
    assert rooms["未明谷"]["label"] == "未明谷12"


def test_duplicate_localmap_names_are_not_collapsed():
    p = parse_localmap_identity(RAW)
    rooms = p["rooms"]
    hits = [(k, v) for k, v in rooms.items() if v["name"] == "集镇小道"]
    assert len(hits) == 2, hits
    assert sorted(k for k, _ in hits) == ["集镇小道1", "集镇小道2"], hits
    assert hits[0][1]["label"] == "集镇小道"
    assert hits[1][1]["label"] == "集镇小道"


def test_duplicate_keys_have_separate_edges():
    p = parse_localmap_identity(RAW)
    e = p["edges"]
    assert e["铁匠铺|east"] == "集镇小道1", e
    assert e["集镇小道1|west"] == "铁匠铺", e
    assert e["集镇小道1|east"] == "杂货铺", e
    assert e["杏子林|east"] == "集镇小道2", e
    assert e["集镇小道2|west"] == "杏子林", e


def test_legacy_parser_still_collapses_for_compatibility():
    """A1.1 只新增候选层；旧 parse_localmap 暂不改变生产行为。"""
    p = parse_localmap(RAW)
    hits = [k for k, v in p["rooms"].items() if v.get("name", k) == "集镇小道"]
    assert hits == ["集镇小道"], p["rooms"].keys()


if __name__ == "__main__":
    test_numeric_localmap_labels_are_preserved()
    test_duplicate_localmap_names_are_not_collapsed()
    test_duplicate_keys_have_separate_edges()
    test_legacy_parser_still_collapses_for_compatibility()
    print("localmap identity tests ok")
