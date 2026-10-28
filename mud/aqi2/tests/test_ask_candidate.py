"""P3-E1：quest.action=ask 时要生成 ask 候选，不跳过。"""
import os, sys, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))


def load_plugin():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "plugins", "stage_retrieve", "main.py")
    spec = importlib.util.spec_from_file_location("sr_ask", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_ask_present_candidate():
    m = load_plugin()
    w = {"quest": {"has_task": True, "action": "ask testnpc about 闯荡江湖",
                   "raw": "向游鲲翼打听闯荡江湖"}}
    st = {"location": "柳秀山庄正厅", "npcs": ["Testnpc"], "exits": ["south"],
          "inventory": [], "hp_num": {}, "room_items": []}
    m.stage_retrieve({}, st, w)
    cmds = [c.get("cmd") for c in (w.get("candidates_raw") or [])]
    assert any(str(c).lower().startswith("ask testnpc") and "闯荡江湖" in str(c) for c in cmds), cmds


def test_ask_topic_punctuation_still_candidate():
    m = load_plugin()
    w = {"quest": {"has_task": True, "action": "ask testnpc about 闯荡江湖",
                   "topics": ["闯荡江湖！！"], "raw": "向游鲲翼打听闯荡江湖！！"}}
    st = {"location": "柳秀山庄正厅", "npcs": ["Testnpc"], "exits": ["south"],
          "inventory": [], "hp_num": {}, "room_items": []}
    m.stage_retrieve({}, st, w)
    cmds = [c.get("cmd") for c in (w.get("candidates_raw") or [])]
    assert any(str(c).lower().startswith("ask testnpc") and "闯荡江湖" in str(c) for c in cmds), cmds


def test_ask_absent_no_fake_candidate():
    m = load_plugin()
    w = {"quest": {"has_task": True, "action": "ask testnpc about 闯荡江湖"},
         "npc_seen": {}}
    st = {"location": "西厢房", "npcs": [], "exits": ["east"], "inventory": [],
          "hp_num": {}, "room_items": []}
    m.stage_retrieve({}, st, w)
    cmds = [c.get("cmd") for c in (w.get("candidates_raw") or [])]
    assert not any(str(c).lower().startswith("ask testnpc") for c in cmds), cmds


if __name__ == "__main__":
    test_ask_present_candidate(); test_ask_topic_punctuation_still_candidate()
    test_ask_absent_no_fake_candidate()
    print("ask candidate tests ok")
