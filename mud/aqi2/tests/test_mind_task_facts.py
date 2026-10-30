"""R2：MUD 决策面也要有「任务要求 / 游戏是否确认完成 / 背包数量 / 刚做成的」事实。

来源：用户 12:2x「确定，去修吧」。现场：12:01 她 `jq` 后立刻 `buy gang jian`
（今天第 3 次，钢剑×3），因为 MUD prompt 只有 `任务=jq 原句` 与 `身上=名单`
（mind.py:172/179）；M9/M10 只修了 QQ 侧的 selfstate。
参考：Voyager@55e45a8 prompts/action_template.txt（Inventory 带数量）、
      agents/critic.py:26-40（用当步 observation 判任务是否达成）。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r2-rt-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r2-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import mind

P = os.path.join(os.path.dirname(__file__), "..", "..", "aqi", "mind", "mind.py")


def test_inventory_shows_counts():
    st = {"inventory": ["Gang jian", "Shaodaozi", "Jitui"],
          "inventory_counts": {"Gang jian": 3, "Shaodaozi": 20}}
    got = mind._inv_text(st)
    assert got == ["Gang jian×3", "Shaodaozi×20", "Jitui"], got


def test_task_facts_say_game_has_not_confirmed():
    w = {"quest": {"has_task": True, "finished": False,
                   "raw": "帮武师去铁匠铺买一把钢剑，去酒铺买一壶烧刀子酒，回来交给武师"}}
    f = mind._task_facts(w)
    assert "买一把钢剑" in f["任务要求"], f
    assert "还没说完成" in f["任务确认"], f


def test_task_facts_finished_only_from_game():
    w = {"quest": {"has_task": True, "finished": True, "raw": "x"}}
    assert mind._task_facts(w)["任务确认"] == "已完成"
    # 没有任务时不要编
    assert "任务确认" not in mind._task_facts({"quest": {}})


def test_did_text_lists_real_successes_with_location():
    w = {"last_command_results": [
        {"cmd": "buy Gang jian", "ok": True, "loc": "铁匠铺"},
        {"cmd": "east", "ok": True, "loc": "集镇小道"},
        {"cmd": "buy Gang jian", "ok": False, "loc": "集镇小道"},
    ]}
    got = mind._did_text(w)
    assert got == [
        "在铁匠铺：buy Gang jian 成功",
        "在集镇小道：east 成功",
        "在集镇小道：buy Gang jian 没成",
    ], got


def test_did_text_reports_unknown_after_failure():
    """M19a：未知动作不能被当成不存在；她要看到 south 结果未知。"""
    w = {"last_command_results": [
        {"cmd": "south", "ok": False, "known": False, "loc": "集镇小道"},
        {"cmd": "look", "ok": True, "known": True, "loc": "集镇小道"},
    ]}
    got = mind._did_text(w)
    assert got == [
        "在集镇小道：south 结果未知",
        "在集镇小道：look 成功",
    ], got


def test_prompt_uses_the_new_facts():
    src = open(P, encoding="utf-8").read()
    assert '"身上": _inv_text(state)' in src
    assert '"任务确认": _task_facts(world)' in src
    assert '"刚做成的": _did_text(world)' in src
    assert '"答应过": _commit_text()' in src


def test_commit_text_is_open_commitments_only():
    from aqi.social import commitments
    old = commitments.open_items
    commitments.open_items = lambda: [{"what": "翻这两样东西"}, {"what": ""}]
    try:
        assert mind._commit_text() == ["翻这两样东西"]
    finally:
        commitments.open_items = old


if __name__ == "__main__":
    test_inventory_shows_counts()
    test_task_facts_say_game_has_not_confirmed()
    test_task_facts_finished_only_from_game()
    test_did_text_lists_real_successes_with_location()
    test_did_text_reports_unknown_after_failure()
    test_prompt_uses_the_new_facts()
    test_commit_text_is_open_commitments_only()
    print("mind task facts tests ok")
