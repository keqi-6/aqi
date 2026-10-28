import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.body import Body
from aqi2.world import Room
from aqi2.result import judge
from aqi2.session import Session
from aqi2.observe import parse

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "cli_capture.jsonl")
def raw(cmd):
    for line in open(FIX, encoding="utf-8"):
        r = json.loads(line)
        if r["cmd"] == cmd: return r["raw"]
    return ""

def test_body():
    b = Body.from_hp(parse("hp", raw("hp")).parsed)
    assert b.water == 0 and b.food == 131 and b.qi == 100
    assert b.observed_at > 0
    assert 0 <= b.ratio("water") <= 1

def test_room():
    r = Room.from_look(parse("look", raw("look")).parsed)
    assert r.name == "柳秀山庄正厅"
    assert "A shu" in r.npcs and "east" in r.exits
    assert "你走进此屋" in r.desc

def test_result():
    r = judge("drink hulu", {"water": 0}, {"water": 30}, "你喝了几口清水。")
    assert r.ok and r.changes["water"] == (0, 30)
    r2 = judge("drink hulu", {"water": 0}, {"water": 0}, "什么？")
    assert not r2.ok

def test_session_fake():
    class Fake:
        def send(self, cmd, timeout=12):
            if cmd == "hpbrief": return "#350,9531,0,1030,1000\n#100,100,100,125,125,125\n> "
            return raw(cmd)
        def send_paged(self, cmd, timeout=20, max_pages=12):
            return open(os.path.join(os.path.dirname(__file__), "fixtures", "help_cmds.txt"), encoding="utf-8").read()
        def close(self): pass
    s = Session(Fake())
    assert s.body().food == 131
    assert s.room().name == "柳秀山庄正厅"
    assert s.capabilities().has("look")
    s.close()

if __name__ == "__main__":
    test_body(); test_room(); test_result(); test_session_fake()
    print("aqi2 layers tests ok")
