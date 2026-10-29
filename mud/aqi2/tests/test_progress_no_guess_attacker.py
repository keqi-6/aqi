"""被攻击时不猜“第一个 NPC 就是打我的人”。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-prog-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-prog-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import progress


def test_fighting_does_not_kill_first_npc():
    st = {"status_text": "正在战斗中", "npcs": ["野狗", "流氓"],
          "hp_num": {"water": 50, "food": 50}}
    out = progress.opportunities(st, {})
    cmds = [o.get("cmd") for o in out]
    assert not any(str(c).startswith("kill ") for c in cmds), cmds
    assert "look" in cmds, cmds


if __name__ == "__main__":
    test_fighting_does_not_kill_first_npc()
    print("progress attacker tests ok")
