import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.body import Body
from aqi2.world import Room
from aqi2.mind import drives, choose

def test_drives():
    b = Body(water=0, max_water=300, food=30, max_food=300, status="健康、疲倦")
    d = drives(b)
    assert d.water > d.food > 0
    assert d.sleep > 0

def test_choose_no_force():
    b = Body(water=0, food=0)
    r = Room(name="厅", exits=["north"])
    d, cs = choose(b, r, ["Hulu", "Ye guo"])
    assert cs and any(c.cmd.startswith("look hulu") for c in cs)
    assert any(c.cmd == "north" for c in cs)
    assert cs[0].score >= cs[-1].score

if __name__ == "__main__":
    test_drives(); test_choose_no_force()
    print("aqi2 mind tests ok")
