"""R1：每条命令的事实必须记在**它执行时所在的房间**，不能整批一个地点。

来源：用户 12:2x「重新针对这些做一次 M0 找根因」「确定，去修吧」。
现场（真实）：
- 12:01 批次 `buy Gang jian → east`（铁匠铺买完再 east 回集镇小道），动作记忆
  9564 写成「在集镇小道：buy Gang jian 成功」；08:50 那批无移动，8196 写「在铁匠铺」——对的。
- `place:water` 里铁匠铺/乱石阵的 fill 次数是 0，却有「有水」；尚武堂有茶水（真的）。
根因：
- `turn.run_commands` 返回的 `before` 其实是 batch 结束状态（prev=after 循环）；
- `events.remember_results(world, results, loc)` 与 `learning.learn_supply(..., before, ...)`
  都用这**一个**地点；而每条命令的起止房间其实已经在 `results[i]["changes"]["location"]` 里。
参考：Voyager@55e45a8 prompts/action_template.txt（每步 observation 独立）。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r1-rt-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r1-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import events, learning
from aqi.core import store as S


def test_remember_results_uses_each_command_loc():
    before_n = len(S.recent("events", 80, world="mud"))
    results = [
        {"cmd": "buy Gang jian", "ok": True, "loc": "铁匠铺"},
        {"cmd": "east", "ok": True, "loc": "集镇小道"},
    ]
    events.remember_results({}, results, "集镇小道")   # 批次值故意给错的
    rows = S.recent("events", 80, world="mud")
    texts = [r["text"] for r in rows]
    assert any("在铁匠铺：buy Gang jian" in t for t in texts), texts[:6]
    assert not any("在集镇小道：buy Gang jian" in t for t in texts), texts[:6]
    assert len(rows) >= before_n


def test_learn_supply_credits_the_fill_room_not_batch_end():
    results = [
        {"cmd": "east", "ok": True, "loc": "未明谷"},
        {"cmd": "fill hulu", "ok": True, "loc": "未明谷"},
        {"cmd": "north", "ok": True, "loc": "乱石阵"},
    ]
    st = {"location": "树林", "inventory": ["Hulu"]}
    before = {"location": "乱石阵"}          # batch 结束房间（旧代码会记这里）
    r = learning.learn_supply({}, st, before, ["east", "fill hulu", "north"],
                              "你将葫芦装满清水。\n> ", results=results)
    assert r["filled"] is True, r
    from aqi.world import places
    rooms = {x["room"] for x in places.entries("water")}
    assert "未明谷" in rooms, rooms
    assert "乱石阵" not in rooms and "树林" not in rooms, rooms


def test_run_commands_attaches_per_command_loc():
    from aqi.game.action_runner import run_commands
    states = iter([{"location": "铁匠铺"}, {"location": "集镇小道"}])

    def observe(full=None):
        try:
            return next(states), ""
        except StopIteration:
            return {"location": "集镇小道"}, ""

    def send(cmd):
        return "ok"

    st = {"location": "铁匠铺", "inventory": ["Hulu"]}
    before, allout, results = run_commands(["buy Gang jian", "east"], st, {}, send, observe)
    got = [(r["cmd"], r.get("loc")) for r in results]
    assert got == [("buy Gang jian", "铁匠铺"), ("east", "集镇小道")], got
    assert before["location"] == "集镇小道"   # 旧语义：整批结束房间


def test_learn_supply_falls_back_without_results():
    """旧调用（没有 results）仍按旧语义工作，不崩。"""
    st = {"location": "未明谷", "inventory": ["Hulu"]}
    r = learning.learn_supply({}, st, {"location": "未明谷"}, ["fill hulu"],
                              "你将葫芦装满清水。\n> ")
    assert r["filled"] is True, r


if __name__ == "__main__":
    test_remember_results_uses_each_command_loc()
    test_learn_supply_credits_the_fill_room_not_batch_end()
    test_run_commands_attaches_per_command_loc()
    test_learn_supply_falls_back_without_results()
    print("per-command loc tests ok")
