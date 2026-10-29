"""P6-E：旧 draft + 同会话新消息的 reconcile 纯逻辑。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import reconcile


def test_pending_only_same_conversation_after_trigger():
    rows = [
        {"id": "a", "ts": 10, "kind": "in", "conversation_key": "qq:group:1", "text": "旧"},
        {"id": "b", "ts": 30, "kind": "in", "conversation_key": "qq:group:1", "text": "新1"},
        {"id": "c", "ts": 31, "kind": "in", "conversation_key": "qq:group:2", "text": "别群"},
        {"id": "d", "ts": 32, "kind": "in", "conversation_key": "qq:group:1", "text": "新2"},
    ]
    out = reconcile.pending_after(rows, "qq:group:1", "a", trigger_ts=10)
    assert [r["id"] for r in out] == ["b", "d"], out


def test_prompt_includes_draft_and_pending():
    p = reconcile.build_prompt("旧草稿", [
        {"text": "新1", "who": "u1", "ts": 30},
        {"text": "新2", "who": "u2", "ts": 31},
    ], [])
    assert "旧草稿" in p and "新1" in p and "新2" in p
    assert "多个话题" in p
    assert "SILENT" in p


def test_choose_final_silent():
    assert reconcile.choose_final("[SILENT]") == ""
    assert reconcile.choose_final("  ") == ""
    assert reconcile.choose_final("整合回复") == "整合回复"


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("reconcile tests ok")
