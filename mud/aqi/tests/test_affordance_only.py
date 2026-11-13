"""P2：候选只枚举原始可得，不由程序按需求/词表/效用筛选。"""
import importlib.util
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, ROOT)


def _load(name, rel):
    p = os.path.join(ROOT, "plugins", name, "main.py")
    spec = importlib.util.spec_from_file_location(name + "_p2", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _state(water=0, food=0):
    return {"location": "集镇小道", "exits": ["south", "north"],
            "inventory": ["Hulu", "Ye guo"], "room_items": ["Bone"],
            "npcs": ["Shenayun"], "hp_num": {"water": water, "food": food}}


def test_affordances_do_not_depend_on_hp():
    m = _load("stage_retrieve", "")
    w0, w1 = {}, {}
    m.stage_retrieve({}, _state(0, 0), w0)
    m.stage_retrieve({}, _state(300, 300), w1)
    assert (w0.get("affordances") or {}) == (w1.get("affordances") or {}), (w0, w1)
    assert w0.get("candidates_raw") == [] and w1.get("candidates_raw") == []


def test_affordances_are_raw_lists():
    m = _load("stage_retrieve", "")
    w = {}
    m.stage_retrieve({}, _state(), w)
    a = w.get("affordances") or {}
    assert a.get("exits") == ["south", "north"], a
    assert a.get("inventory") == ["Hulu", "Ye guo"], a
    assert a.get("items") == ["Bone"], a
    assert a.get("npcs") == ["Shenayun"], a


def test_no_semantic_wordlists_or_thresholds():
    src = open(os.path.join(ROOT, "plugins", "stage_retrieve", "main.py"), encoding="utf-8").read()
    for bad in ("CONTAINERS", "FOODS", "num(", "<150", "<200", "jq", "shop", "sleep"):
        assert bad not in src, bad


def test_stage_select_has_no_utility_or_random():
    src = open(os.path.join(ROOT, "plugins", "stage_select", "main.py"), encoding="utf-8").read()
    for bad in ("utility", "random", "rank(", "top["):
        assert bad not in src, bad


def test_mind_prompt_has_no_program_suggestions():
    src = open(os.path.join(ROOT, "aqi", "mind", "mind.py"), encoding="utf-8").read()
    for bad in ("候选动作（按经验排序）", "眼前可以做的事", "此刻可能想做的事",
                "可以试试", "可以的办法", "工作记忆", "路线步骤", "任务路线"):
        assert bad not in src, bad


if __name__ == "__main__":
    test_affordances_do_not_depend_on_hp()
    test_affordances_are_raw_lists()
    test_no_semantic_wordlists_or_thresholds()
    test_stage_select_has_no_utility_or_random()
    test_mind_prompt_has_no_program_suggestions()
    print("affordance-only tests ok")
