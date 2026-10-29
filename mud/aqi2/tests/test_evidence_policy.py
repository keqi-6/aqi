"""P4-D：没有记录的人/事，提示必须要求承认没印象，不用用户词拼经历。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import evidence


def test_no_evidence_rule_is_explicit():
    r = evidence.NO_EVIDENCE_RULE
    assert "没印象" in r
    assert "没打过交道" in r
    assert "不要用对方话里的词" in r


def test_known_facts_are_not_invented():
    assert evidence.render_known([]) == ""
    one = evidence.render_known(["武师让我买钢剑"])
    assert "武师" in one
    assert "本会话" in one


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("evidence policy tests ok")
