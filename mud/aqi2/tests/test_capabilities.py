import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.capabilities import Capabilities
FIX = os.path.join(os.path.dirname(__file__), "fixtures", "help_cmds.txt")
def test_caps():
    c = Capabilities.from_help(open(FIX, encoding="utf-8").read())
    assert c.has("look") and c.has("score") and c.has("hp")
    assert not c.has("definitely_not_a_command")
if __name__ == "__main__":
    test_caps(); print("aqi2 caps tests ok")
