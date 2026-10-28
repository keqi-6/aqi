import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.containers import Container
from aqi2.observe import parse
from aqi2.body import Body
from aqi2.world import Room
from aqi2.mind import choose

def test_empty():
    c = Container.from_item("hulu", parse("look hulu", "葫芦(Hulu) ◇容器类◇\n这是一个葫芦。").parsed)
    assert c and c.empty and c.known

def test_full():
    c = Container.from_item("hulu", parse("look hulu", "葫芦(Hulu) ◇容器类◇\n里面装满了清水。").parsed)
    assert c and not c.empty and c.known and "满" in c.level

def test_candidates():
    b = Body(water=0, food=0)
    r = Room(name="厅", exits=["north"])
    _, cs = choose(b, r, ["Hulu"], {"hulu": Container("hulu", empty=True, known=True)})
    assert not any(c.cmd.startswith("drink") for c in cs)
    assert any(c.cmd == "fill Hulu" for c in cs)

if __name__ == "__main__":
    test_empty(); test_full(); test_candidates()
    print("aqi2 container tests ok")
