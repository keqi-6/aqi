"""M11：水的事实要带「是什么/怎么知道的/证据」，失败只降级不整条作废。

来源：用户 10-30 12:02「听说和亲自见显示区分」+「她有了太多错误记忆」。
现场：store facts 8429 本来是对的 ——「未明谷：能装水（溪水）」，evidence=raw 的
      「…一条蜿蜒的小溪(river)」，却被后面的 fill 失败 forget 成 invalid；
      重新学回的 8725「未明谷：有水」没有 what/evidence → brief 只剩「记得：未明谷」
      → 她编出「谷里那口井」（未明谷只有小溪，井在柳秀山庄园子）。
      （测试里房间名改成 测试谷A/测试桥B/测试林C，避免和其它用例共用库时互相污染。）
参考：generative_agents@fe05a71 spatial_memory.py:1-123（房间→物件，按观察长出来）；
      Voyager@55e45a8 agents/action.py:33-60（位置→内容，只有 Invalid 才移除）。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-water-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-water-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import places
from aqi.mind import info, selfstate
from aqi.core import presence
from aqi.social import notable


def _fresh():
    for kind in ("water",):
        for r in places._rows(kind):
            try:
                from aqi.core import store as S
                S.mark_status(r["id"], "invalid", "test reset")
            except Exception:
                pass


def test_learn_keeps_what_and_evidence_when_later_call_has_none():
    _fresh()
    places.learn("water", "测试谷A", source="suspect", conf=0.8,
                 evidence="耳边听到了溪水叮咚的声音，原来不远处有一条蜿蜒的小溪(river)",
                 extra={"how": "fill", "what": "溪水"})
    # 后来一次不带 extra 的 confirmed（fill 成功）不能把「溪水/证据」抹掉
    places.learn("water", "测试谷A", source="confirmed", conf=1.0)
    got = places.entries("water")
    row = next(x for x in got if x["room"] == "测试谷A")
    assert row["what"] == "溪水", row
    assert "小溪" in (row.get("evidence") or ""), row
    assert row["source"] == "confirmed", row          # 更强的来源要保留
    assert "溪水" in row["text"], row


def test_fill_failure_does_not_invalidate_the_fact():
    _fresh()
    places.learn("water", "测试谷A", source="suspect", conf=0.8,
                 evidence="小溪(river)", extra={"how": "fill", "what": "溪水"})
    places.mark_fill_failed("water", "测试谷A", why="fill: 这里没有地方可以装水")
    rows = [x for x in places.entries("water") if x["room"] == "测试谷A"]
    assert rows, "fill 失败不能把整条水的事实作废"
    row = rows[0]
    assert row.get("fill_ok") is False, row
    assert row["what"] == "溪水", row
    assert row["text"] != "测试谷A：不能补水", row["text"]


def test_projection_distinguishes_firsthand_from_hearsay():
    _fresh()
    places.learn("water", "测试谷A", source="confirmed", conf=1.0,
                 evidence="小溪(river)", extra={"how": "fill", "what": "溪水"})
    presence.cycle_state = lambda *a, **k: {"ok": True, "age_s": 1, "reason": "ok"}
    st = {"location": "酒铺", "look_at": 1_700_000_000.0, "hp_at": 1_700_000_000.0,
          "look_ok": True, "hp_num": {"water": 10, "food": 10}}
    d = selfstate.tick({"last_state": st}, st)
    note = d["mud"]["水源"]
    assert "测试谷A" in note and "溪水" in note, note
    assert "亲手" in note or "亲见" in note or "亲眼" in note, note

    # 听说的来源要显式说“没亲眼见过”
    _fresh()
    places.learn("water", "测试桥B", source="npc", conf=0.6, extra={"how": "fill", "what": "河水"})
    d = selfstate.tick({"last_state": st}, st)
    note = d["mud"]["水源"]
    assert "听说" in note and ("没亲眼" in note or "没见过" in note), note


def test_projection_admits_gap_when_what_unknown():
    _fresh()
    places.learn("water", "测试林C", source="observed", conf=0.7)
    presence.cycle_state = lambda *a, **k: {"ok": True, "age_s": 1, "reason": "ok"}
    st = {"location": "酒铺", "look_at": 1_700_000_000.0, "hp_at": 1_700_000_000.0,
          "look_ok": True, "hp_num": {"water": 10, "food": 10}}
    d = selfstate.tick({"last_state": st}, st)
    note = d["mud"]["水源"]
    assert "测试林C" in note and "记不清" in note, note


def test_ambiguous_place_is_not_usable_for_planning():
    """A1.3c：旧同名房的事实不能继续进规划。"""
    _fresh()
    places.learn("water", "测试歧义房", source="suspect", conf=0.8,
                 evidence="井", extra={"how": "fill", "what": "井水"})
    from aqi.core import store as S
    row = next(x for x in places._rows("water") if x["room"] == "测试歧义房")
    S.set_meta(row["id"], {"room": "测试歧义房", "ambiguous": True,
                           "legacy_room": "集镇小道", "evidence": "井"})
    assert "测试歧义房" not in places.load().get("water", []), places.load()


def test_notable_no_longer_writes_water_food_noise():
    raw = "酒铺 - \n老汉说道：进来喝点酒暖暖身子吧。\n葫芦(Hulu) 三十文\n"
    facts = notable.extract(raw, room="酒铺")
    kinds = {f["kind"] for f in facts}
    assert "饮水信息" not in kinds and "食物信息" not in kinds, kinds



def test_feedback_learning_fill_failure_does_not_invalidate_the_fact():
    """P0-1：feedback_learning 也是 water 写者，fill 失败不能整条 forget。

    来源：用户 10-30 12:03「太多错误记忆」；上一轮 M11 只改了 learning.py。
    现场 raw 104314：酒铺 fill hulu -> 「这里没有地方可以装水。」
    """
    _fresh()
    places.learn("water", "测试谷A", source="confirmed", conf=1.0,
                 evidence="小溪(river)", extra={"how": "fill", "what": "溪水"})
    from aqi.game.feedback_learning import learn_results
    learn_results({}, [{"cmd": "fill hulu", "raw": "这里没有地方可以装水。"}], "测试谷A")
    rows = [x for x in places.entries("water") if x["room"] == "测试谷A"]
    assert rows, "feedback_learning 不能把整条水事实作废"
    assert rows[0]["what"] == "溪水", rows


def test_both_writers_fill_failure_keeps_fact():
    """生产顺序：learn_supply 先 mark_fill_failed，feedback_learning 后跑。

    旧 feedback_learning 的 forget 会覆盖前者（raw 104314 的真实顺序）。
    """
    _fresh()
    places.learn("water", "测试谷A", source="confirmed", conf=1.0,
                 evidence="小溪(river)", extra={"how": "fill", "what": "溪水"})
    from aqi.game.learning import learn_supply
    from aqi.game.feedback_learning import learn_results
    learn_supply({}, {"location": "测试谷A", "inventory": ["Hulu"]},
                 {"location": "测试谷A"}, ["fill hulu"],
                 "这里没有地方可以装水。\n")
    learn_results({}, [{"cmd": "fill hulu", "raw": "这里没有地方可以装水。"}], "测试谷A")
    rows = [x for x in places.entries("water") if x["room"] == "测试谷A"]
    assert rows and rows[0]["what"] == "溪水", rows
    assert rows[0]["fill_ok"] is False, rows


def test_notable_ignores_chat_nicknames():
    """M16/P1-6：HINT 只能从场景行抽，不能把 QQ 昵称 (wxynz)/(jsload) 当命令。"""
    raw = ("【北侠QQ群】桃花岛-王牧野(wxynz)(1205623525): 我要崛起了\n"
           "【谣言】某人: 听说本笨(jsload)在百晓生任务中获得一颗风☆精金!\n"
           "这里有一条小溪(river)，你可以看看(look)。")
    facts = notable.extract(raw, "未明谷")
    text = " ".join(f["text"] for f in facts)
    assert "wxynz" not in text, text
    assert "jsload" not in text, text
    assert "river" in text or "look" in text, text


def test_water_line_prefers_current_room():
    """M16/P2-8：站在水源房间时不能说“此处无水源”。"""
    _fresh()
    places.learn("water", "测试谷A", source="confirmed", conf=1.0,
                 evidence="小溪(river)", extra={"how": "fill", "what": "溪水"})
    note = selfstate._water_line({"water_here": "测试谷A"}, "测试谷A")
    assert "此处有" in note and "溪水" in note, note
    assert "此处无水源" not in note, note

    _fresh()
    places.learn("water", "测试桥B", source="suspect", conf=0.8,
                 evidence="桥下流水", extra={"how": "fill", "what": "桥下流水"})
    places.mark_fill_failed("water", "测试桥B", why="fill: 这里没有地方可以装水")
    note = selfstate._water_line({"water_here": None}, "测试桥B")
    assert "桥下流水" in note, note
    assert "此处无水源" not in note, note


def test_weaker_source_does_not_overwrite_specific_what():
    """M16：新来源更弱时，不能把 already-evidenced 的 what 覆盖掉。"""
    _fresh()
    places.learn("water", "测试桥B", source="suspect", conf=0.8,
                 evidence="桥下流水缓缓流过", extra={"how": "fill", "what": "桥下流水"})
    places.learn("water", "测试桥B", source="observed", conf=0.7,
                 extra={"what": "溪水"})
    row = next(x for x in places.entries("water") if x["room"] == "测试桥B")
    assert row["what"] == "桥下流水", row


if __name__ == "__main__":
    test_learn_keeps_what_and_evidence_when_later_call_has_none()
    test_fill_failure_does_not_invalidate_the_fact()
    test_projection_distinguishes_firsthand_from_hearsay()
    test_projection_admits_gap_when_what_unknown()
    test_ambiguous_place_is_not_usable_for_planning()
    test_notable_no_longer_writes_water_food_noise()
    test_feedback_learning_fill_failure_does_not_invalidate_the_fact()
    test_both_writers_fill_failure_keeps_fact()
    test_notable_ignores_chat_nicknames()
    test_water_line_prefers_current_room()
    test_weaker_source_does_not_overwrite_specific_what()
    print("water fact tests ok")
