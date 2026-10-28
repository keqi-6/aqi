import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.help import topics, commands
FIX = os.path.join(os.path.dirname(__file__), "fixtures", "help_cmds.txt")
def test_topics_commands():
    raw = open(FIX, encoding="utf-8").read()
    t = topics("cmds ：命令说明\ntasks ：任务")
    assert "cmds" in t and "tasks" in t
    c = commands(raw)
    assert any("look" in v for v in c.values())
    assert any("score" in v for v in c.values())
if __name__ == "__main__":
    test_topics_commands(); print("aqi2 help tests ok")
