"""P2：问话是心智的选择，不是程序候选。

旧契约（P3-E1）要求 quest.action=ask 时生成 ask 候选；P2 后 stage_retrieve
只返回原始可得（含 npcs），ask/jq/路线都交给心智。
"""
import os, sys, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))


def load_plugin():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "plugins", "stage_retrieve", "main.py")
    spec = importlib.util.spec_from_file_location("sr_ask", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_present_npc_is_raw_affordance_only():
    m = load_plugin()
    w = {"quest": {"has_task": True, "action": "ask testnpc about 闯荡江湖",
                   "raw": "向游鲲翼打听闯荡江湖"}}
    st = {"location": "柳秀山庄正厅", "npcs": ["Testnpc"], "exits": ["south"],
          "inventory": [], "hp_num": {}, "room_items": []}
    m.stage_retrieve({}, st, w)
    assert w.get("candidates_raw") == [], w.get("candidates_raw")
    assert "Testnpc" in (w.get("affordances") or {}).get("npcs", []), w


def test_absent_npc_is_not_invented():
    m = load_plugin()
    w = {"quest": {"has_task": True, "action": "ask testnpc about 闯荡江湖"},
         "npc_seen": {}}
    st = {"location": "西厢房", "npcs": [], "exits": ["east"], "inventory": [],
          "hp_num": {}, "room_items": []}
    m.stage_retrieve({}, st, w)
    assert w.get("candidates_raw") == [], w.get("candidates_raw")
    assert (w.get("affordances") or {}).get("npcs") == [], w


if __name__ == "__main__":
    test_present_npc_is_raw_affordance_only()
    test_absent_npc_is_not_invented()
    print("ask candidate tests ok")
