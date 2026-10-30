"""M9：背包数量必须从 raw 一路带到「此刻的她」（不能只剩名字）。

来源：用户 10-30 11:51 在 QQ 里问「你背包里有多少东西啊」；
现场：raw `钢剑(Gang jian)×2 / 烧刀子×20 / 葫芦×28 / 烤鸡腿×11`，
      last_state.inventory 只有 5 个裸名，她答「一壶/一个/一只/一把」。
根因：parse.inventory_counts 存在，但 inventory_detail 不带它，
      aqi2/persist._merge_last_state 的 "i" 分支只写名单。
参考：Voyager@55e45a8 prompts/action_template.txt（Inventory (xx/36) 带数量）。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-inv-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-inv-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.body import parse
from aqi2 import persist

I_RAW = """┌─────────────────[食  物]─────────────────┐
│烧刀子(Shaodaozi)×20    葫芦(Hulu)×28           烤鸡腿(Bone)×11          │
│烤鸡腿(Jitui)                                                               │
├─────────────────[其  它]─────────────────┤
│钢剑(Gang jian)×2                                                          │
└─────────────────────────────北大侠客行────┘
> """


def test_detail_carries_counts():
    d = parse.inventory_detail(I_RAW)
    assert "Gang jian" in d["inventory"], d
    assert d.get("counts", {}).get("Gang jian") == 2, d
    assert d.get("counts", {}).get("Shaodaozi") == 20, d
    assert "Jitui" not in d.get("counts", {}), "只有 1 个的不写数量，别编"


def test_merge_keeps_counts_in_last_state():
    st = {}
    ok = persist._merge_last_state if hasattr(persist, "_merge_last_state") else None
    from aqi2 import persist as P
    # 走公开入口：合并一条 i 观察
    obs = type("O", (), {"cmd": "i", "parsed": parse.inventory_detail(I_RAW),
                         "raw": I_RAW, "at": 1_700_000_000.0})()
    new = P.merge_last_state(st, obs) if hasattr(P, "merge_last_state") else P._merge_last_state(st, obs)
    assert new["inventory_counts"]["Gang jian"] == 2, new.get("inventory_counts")
    assert new["inventory_count"] == len(new["inventory"])


def test_brief_renders_counts():
    from aqi.mind import selfstate
    state = {"location": "集镇小道", "look_at": 1_700_000_000.0, "hp_at": 1_700_000_000.0,
             "look_ok": True, "hp_num": {"water": 50, "food": 50},
             "inventory": ["Gang jian", "Shaodaozi", "Jitui"],
             "inventory_counts": {"Gang jian": 2, "Shaodaozi": 20}}
    from aqi.core import presence
    presence.cycle_state = lambda *a, **k: {"ok": True, "age_s": 1, "reason": "ok"}
    d = selfstate.tick({"last_state": state}, state)
    assert "Gang jian×2" in (d["mud"].get("带着") or []), d["mud"].get("带着")
    text = selfstate.brief("private", "")
    assert "Gang jian×2" in text and "Shaodaozi×20" in text, text
    assert "Jitui×1" not in text, "数量 1 不写 ×1"


if __name__ == "__main__":
    test_detail_carries_counts()
    test_merge_keeps_counts_in_last_state()
    test_brief_renders_counts()
    print("inventory counts tests ok")
