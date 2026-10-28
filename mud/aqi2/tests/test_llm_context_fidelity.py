"""P3-QA1：raw 里的事实必须出现在 LLM 真正收到的消息里。"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import mind


def _capture(world, state):
    seen = {}
    class Fake:
        @staticmethod
        def chat(messages, **kw):
            seen["u"] = messages[1]["content"]
            return '{"think":"看看","action":"idle"}'
    old = mind._llmcfg.chat
    mind._llmcfg.chat = Fake.chat
    try:
        mind.decide(state, world, {"口渴": 1.0})
    finally:
        mind._llmcfg.chat = old
    return json.loads(seen["u"])


def test_jq_and_money_in_llm_context():
    st = {"location": "A", "hp_num": {"water": 20, "food": 90}, "exits": ["south"],
          "screen": "A -", "inventory": ["Hulu"], "room_items": [], "npcs": []}
    w = {"jq_hint": "去药铺买药(buy yao)，吃药(eat yao)",
         "quest": {"goal": "买药治好身上的伤"}, "money": "1黄金",
         "water_left": "壶是空的或不知道"}
    ctx = _capture(w, st)
    assert "去药铺买药" in str(ctx.get("任务")), ctx.get("任务")
    assert "买药治好" in str(ctx.get("任务目标")), ctx.get("任务目标")
    assert "1黄金" in str(ctx.get("钱")), ctx.get("钱")


def test_context_matrix_from_state():
    st = {"location": "集镇小道",
          "hp_num": {"water": 20, "max_water": 300, "food": 90, "max_food": 300},
          "exits": ["south", "east"], "screen": "集镇小道 -",
          "inventory": ["Hulu"], "room_items": ["Ye guo"],
          "npcs": ["Yang yongfu"], "status_text": "健康"}
    w = {"jq_hint": "去药铺买药", "quest": {"goal": "买药"},
         "money": "1黄金", "shop": [{"name": "葫芦", "id": "Hulu", "price": "二十文"}]}
    ctx = _capture(w, st)
    assert ctx["出口"] == ["south", "east"], ctx["出口"]
    assert "Hulu" in ctx["身上"], ctx["身上"]
    assert "Ye guo" in ctx["地上"], ctx["地上"]
    assert "Yang yongfu" in ctx["周围的人"], ctx["周围的人"]
    assert "二十文" in str(ctx["店里的东西"]), ctx["店里的东西"]
    assert "1黄金" in str(ctx["钱"]), ctx["钱"]
    assert "去药铺买药" in str(ctx["任务"]), ctx["任务"]


def test_fixture_raw_to_context():
    import json as _j
    raw = ""
    for line in open(os.path.join(os.path.dirname(__file__), "fixtures", "cli_capture.jsonl"), encoding="utf-8"):
        r = _j.loads(line)
        if r.get("cmd") == "look":
            raw = r["raw"]; break
    assert raw
    from aqi.body import parse
    p = parse.look(raw)
    st = {"location": p.get("room"), "exits": p.get("exits"), "npcs": p.get("npcs"),
          "screen": raw, "inventory": [], "room_items": [], "hp_num": {}}
    ctx = _capture({}, st)
    assert ctx["出口"] == p["exits"], ctx["出口"]
    assert "You kunyi" in ctx["周围的人"], ctx["周围的人"]


def test_shop_weather_hp_and_stale_quest():
    st = {"location": "药铺", "hp_num": {"water": 20, "max_water": 300, "food": 91, "max_food": 300},
          "exits": ["southwest"], "screen": "药铺", "inventory": ["Hulu"],
          "room_items": ["paizi"], "npcs": ["Xue muhua"],
          "shop": [{"name": "金创药", "id": "Jinchuang yao", "price": "五十两白银"}],
          "weather": {"season": "阳春", "desc": "起风了"}}
    w = {"jq_hint": "向游鲲翼打听闯荡江湖！！",
         "quest": {"raw": "去药铺买药", "goal": "买药治好身上的伤"},
         "money": "", "water_left": "壶是空的或不知道"}
    ctx = _capture(w, st)
    assert "五十两" in str(ctx.get("店里的东西")), ctx.get("店里的东西")
    assert "阳春" in str(ctx.get("天气")), ctx.get("天气")
    assert "20" in str(ctx.get("身体数值")), ctx.get("身体数值")
    assert "买药治好" not in str(ctx.get("任务目标")), ctx.get("任务目标")


def test_hp_age_in_context():
    st = {"location": "药铺", "hp_num": {"water": 0, "max_water": 300},
          "hp_stale": 120, "exits": [], "inventory": [], "room_items": [], "npcs": []}
    ctx = _capture({"jq_hint": "", "quest": {}}, st)
    assert "120" in str(ctx.get("身体观测")), ctx.get("身体观测")
    assert "过期" in str(ctx.get("身体观测")), ctx.get("身体观测")


def test_cash_from_i_reaches_context():
    raw = "├─────────────────[财  宝]─────────────────┤\n│白银×50                                                                    │\n├─────────────────[食  物]─────────────────┤\n│野果(Ye guo)  葫芦(Hulu)                                                  │\n> "
    from aqi.body import parse
    assert "白银×50" in parse.wealth(raw)
    st = {"location": "药铺", "hp_num": {}, "exits": [], "inventory": ["Hulu"],
          "room_items": [], "npcs": [], "wealth": "白银×50"}
    ctx = _capture({"jq_hint": "", "quest": {}, "money": "白银×50"}, st)
    assert "白银×50" in str(ctx.get("钱")), ctx.get("钱")


if __name__ == "__main__":
    test_jq_and_money_in_llm_context(); test_context_matrix_from_state()
    test_fixture_raw_to_context(); test_shop_weather_hp_and_stale_quest()
    test_hp_age_in_context(); test_cash_from_i_reaches_context()
    print("llm context fidelity tests ok")
