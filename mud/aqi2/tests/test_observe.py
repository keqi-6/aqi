import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.observe import parse

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "cli_capture.jsonl")

def load():
    out = {}
    for line in open(FIX, encoding="utf-8"):
        r = json.loads(line); out[r["cmd"]] = r["raw"]
    return out

def test_look():
    o = parse("look", load()["look"])
    assert o.get("room") == "柳秀山庄正厅"
    assert "east" in o.get("exits") and "A shu" in o.get("npcs")
    assert "你走进此屋" in o.get("desc")
    assert o.get("weather", {}).get("season") == "阳春"

def test_hp():
    o = parse("hp", load()["hp"])
    assert o.get("water") == 0 and o.get("food") == 131
    assert o.get("qi") == 100 and o.get("jing") == 125
    assert "疲倦" in o.get("status_text")

def test_inventory():
    o = parse("i", load()["i"])
    assert "Ye guo" in o.get("inventory") and "Hulu" in o.get("inventory")

def test_score():
    o = parse("score", load()["score"])
    assert o.get("deposit")
    assert o.get("sect") == "无门派"

def test_task_time_item():
    assert parse("jq", load()["jq"]).get("task") == "到票号把钱都给取出来"
    assert parse("time", load()["time"]).get("beijing")
    assert parse("look hulu", load()["look hulu"]).get("container")

if __name__ == "__main__":
    test_look(); test_hp(); test_inventory(); test_score(); test_task_time_item()
    print("aqi2 observe tests ok")
