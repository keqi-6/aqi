"""M10：任务要求与背包事实并列，「是否完成」由模型现判，不由程序写死。

来源：用户 10-28 00:35「任务不应该直接成为意图」；10-30 11:52 真机：
     她在铁匠铺买过钢剑（raw 买前 ×1 → 买后 ×2）却说「铁匠铺还没摸到」，
     用户只好提醒「你再看看任务栏？说不定就可以回去交差呢」。
现场：world.quest 只有 raw/action/tags/finished，jq 原始回显也只有任务原句
     （raw 102387-102388）——程序没有任何「子项已完成」的事实。
参考：Voyager@55e45a8 agents/critic.py:26-40 + prompts/critic.txt
     （拿 Inventory+Task+Context 让模型评估是否达成，不存完成标记）；
     generative_agents@fe05a71 memory_structures/scratch.py:121-159（每轮渲染状态字段）。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-task-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import selfstate
from aqi.core import presence

RAW = "帮武师去铁匠铺买一把钢剑，去酒铺买一壶烧刀子酒，回来交给武师"


def _world(finished=False):
    st = {"location": "酒铺", "look_at": 1_700_000_000.0, "hp_at": 1_700_000_000.0,
          "look_ok": True, "hp_num": {"water": 40, "food": 40},
          "inventory": ["Gang jian", "Shaodaozi"],
          "inventory_counts": {"Gang jian": 2, "Shaodaozi": 20}}
    w = {"last_state": st,
         "quest": {"has_task": True, "finished": bool(finished), "name": "武师",
                   "raw": RAW, "action": "give Gang jian to 武师", "tags": ["buy", "give"]},
         "jq_hint": RAW}
    return w, st


def _no_pause():
    presence.cycle_state = lambda *a, **k: {"ok": True, "age_s": 1, "reason": "ok"}


def test_task_facts_side_by_side():
    _no_pause()
    w, st = _world()
    d = selfstate.tick(w, st)
    m = d["mud"]
    assert RAW in (m.get("任务要求") or ""), m.get("任务要求")
    assert "还没说完成" in (m.get("任务确认") or ""), m.get("任务确认")
    text = selfstate.brief("private", "")
    assert RAW in text, "任务要求原文必须在「此刻」里，模型才知道要什么：" + text
    assert "还没说完成" in text, text
    assert "Gang jian×2" in text, text


def test_never_asserts_completion_from_inventory():
    """程序不能自己下结论说“已完成/已买齐”——那要模型按事实判断。"""
    _no_pause()
    w, st = _world(finished=False)
    text = selfstate.brief("private", "")
    assert "已完成" not in text, text
    assert "买齐" not in text and "可以交差" not in text, text


def test_finished_task_says_so_from_game():
    _no_pause()
    w, st = _world(finished=True)
    d = selfstate.tick(w, st)
    assert "已完成" in (d["mud"].get("任务确认") or ""), d["mud"].get("任务确认")


if __name__ == "__main__":
    test_task_facts_side_by_side()
    test_never_asserts_completion_from_inventory()
    test_finished_task_says_so_from_game()
    print("task facts tests ok")
