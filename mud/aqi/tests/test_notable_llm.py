"""A2：notes 不再由 TALK/HINT 正则写；LLM 观察必须带 raw evidence。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import notable

RAW = ("酒铺 - \n老汉说道：进来喝点酒暖暖身子吧。\n"
       "│烧刀子(Shaodaozi)   │九十文铜板 │\n"
       "【北侠QQ群】某人(wxynz): 这不能记\n")


def _fake(payload):
    def ask(system, user, **kw):
        return payload
    return ask


def test_llm_note_with_evidence_is_accepted():
    payload = ('{"notes":[{"kind":"对话","text":"老汉招客喝酒",'
               '"evidence":"老汉说道：进来喝点酒暖暖身子吧。"}]}')
    got = notable.observe_notes(RAW, "酒铺", llm=_fake(payload))
    assert len(got) == 1 and "老汉" in got[0]["text"], got
    assert got[0]["evidence"] in RAW, got


def test_llm_note_without_evidence_is_rejected():
    payload = ('{"notes":[{"kind":"对话","text":"老汉卖剑","evidence":"老汉卖剑"}]}')
    assert notable.observe_notes(RAW, "酒铺", llm=_fake(payload)) == []


def test_llm_note_from_chat_line_is_rejected():
    payload = ('{"notes":[{"kind":"提示","text":"wxynz","evidence":"【北侠QQ群】某人(wxynz): 这不能记"}]}')
    assert notable.observe_notes(RAW, "酒铺", llm=_fake(payload)) == []


def test_extract_no_longer_writes_dialogue_or_nickname():
    got = notable.extract(RAW, "酒铺")
    text = " ".join(x["text"] for x in got)
    assert "老汉说道" not in text, got
    assert "wxynz" not in text, got
    assert "烧刀子" in text, got


if __name__ == "__main__":
    test_llm_note_with_evidence_is_accepted()
    test_llm_note_without_evidence_is_rejected()
    test_llm_note_from_chat_line_is_rejected()
    test_extract_no_longer_writes_dialogue_or_nickname()
    print("notable llm tests ok")
