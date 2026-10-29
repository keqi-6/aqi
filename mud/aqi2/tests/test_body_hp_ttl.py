"""hp 观测预算：TTL 内复用，限速空回显不清空已知水食。"""
import os, sys, time, tempfile
os.environ.setdefault("AQI_BODY_LOCK", tempfile.mktemp(prefix="aqi-test-body-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body.body import Body

FIX_LOOK = """柳秀山庄正厅 - ★
    这里明显的出口有 east。

    柳秀山庄丫鬟 阿姝(A shu)
> """
FIX_HP = "【食物】 42 / 300\n【饮水】 0 / 300\n【气血】 100 / 100\n【状态】 健康\n"
FIX_INV = "[食 物]\n野果(Ye guo)\n> "


class FakeCLI:
    def __init__(self, hp_raw=FIX_HP):
        self.calls = []
        self.hp_raw = hp_raw

    def send(self, cmd, timeout=None):
        self.calls.append(cmd)
        if cmd == "look":
            return FIX_LOOK
        if cmd == "hp":
            return self.hp_raw
        if cmd == "i":
            return FIX_INV
        return "> "


def test_hp_ttl_and_stale():
    b = Body()
    fake = FakeCLI()
    b._cli = fake
    st1 = b.snapshot(full=True)
    assert st1["water"] == 0 and st1["food"] == 42
    n_hp = fake.calls.count("hp")
    st2 = b.snapshot(full=True)
    assert fake.calls.count("hp") == n_hp          # TTL 内不再发 hp
    assert st2["water"] == 0 and st2["food"] == 42
    assert st2.get("hp_stale") is not None

    b._hp_at -= 31
    b._last_hp_sent -= 31      # TTL 到期；协议窗口也必须已过
    st3 = b.snapshot(full=True)
    assert fake.calls.count("hp") == n_hp + 1
    assert st3["water"] == 0 and st3["food"] == 42


def test_hp_rate_limit_does_not_clear():
    b = Body()
    b._cli = FakeCLI("你用HP太频繁了，请尽量使用hpbrief命令，节约系统资源，谢谢。\n> ")
    st1 = b.snapshot(full=True)
    assert st1.get("hp_num") in (None, {}) or st1.get("water") is None
    # 先放一份已知值，再让下一次 hp 限速
    b._last_hp = {"food": 42, "water": 0, "max_food": 300, "max_water": 300}
    b._hp_at = 0
    st2 = b.snapshot(full=True)
    assert st2["water"] == 0 and st2["food"] == 42
    assert st2.get("hp_stale") is not None


if __name__ == "__main__":
    test_hp_ttl_and_stale(); test_hp_rate_limit_does_not_clear()
    print("body hp ttl tests ok")
