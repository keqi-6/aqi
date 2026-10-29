"""召回由 LLM 按处境选择；程序只做宽候选与格式校验。"""
import os, sys, tempfile, json

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-rec-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-rec-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.memory import recall_llm

CANDS = [
    {"id": 1, "text": "未明谷的溪水能装满葫芦"},
    {"id": 2, "text": "酒铺可以买酒喝"},
    {"id": 3, "text": "群里在聊显卡驱动"},
    {"id": 4, "text": "上次在药铺问水，伙计说不知道"},
]


def _fake(payload, calls):
    def f(system, user, temp=0.3, max_tokens=400, module="", **kw):
        calls.append(module)
        return payload
    return f


def test_llm_picks_relevant_memories():
    calls = []
    out = recall_llm.select("哪里能喝水", "地点：集镇小道；水 0",
                            CANDS, k=3, llm=_fake('{"use":[0,1]}', calls))
    assert calls == ["recall_llm"]
    assert [c["id"] for c in out] == [1, 2]


def test_empty_selection_returns_empty():
    out = recall_llm.select("随便", "地点：某处", CANDS, k=3,
                            llm=_fake('{"use":[]}', []))
    assert out == []


def test_bad_json_falls_back_to_program_order():
    out = recall_llm.select("哪里能喝水", "地点：集镇小道", CANDS, k=2,
                            llm=_fake("not json", []))
    assert [c["id"] for c in out] == [1, 2]


def test_out_of_range_ids_ignored():
    out = recall_llm.select("哪里能喝水", "地点：集镇小道", CANDS, k=3,
                            llm=_fake('{"use":[1, 99, "x", 3]}', []))
    assert [c["id"] for c in out] == [2, 4]


if __name__ == "__main__":
    test_llm_picks_relevant_memories()
    test_empty_selection_returns_empty()
    test_bad_json_falls_back_to_program_order()
    test_out_of_range_ids_ignored()
    print("recall_llm tests ok")
