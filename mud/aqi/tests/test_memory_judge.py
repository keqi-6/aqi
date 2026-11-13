"""记忆写入必须由 LLM 判断：记什么、多重要；程序只校验和落库。"""
import os, sys, tempfile, json

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-mjudge-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-mjudge-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.memory import judge
from aqi.core import store as S


def _results():
    return [{"cmd": "fill hulu", "ok": True, "known": True,
             "changes": {"water": (0, 30)}},
            {"cmd": "drink hulu", "ok": True, "known": True}]


def _fake(payload, calls):
    def f(system, user, temp=0.3, max_tokens=400, module="", **kw):
        calls.append(module)
        return payload
    return f


def test_llm_decides_what_to_remember():
    calls = []
    payload = json.dumps({"remember": [
        {"text": "未明谷的溪水能装满葫芦，喝了水就够走一段", "kind": "lesson",
         "importance": 0.8, "why": "下次渴了还来"}]}, ensure_ascii=False)
    out = judge.reflect_turn({}, _results(), "未明谷", "你将葫芦装满清水。你拿起葫芦喝了几口。",
                             llm=_fake(payload, calls))
    assert calls == ["memory_judge"]
    assert len(out) == 1 and out[0]["kind"] == "lesson"
    rows = S.query("events", "溪水 葫芦", k=5)
    hit = [r for r in rows if "装满葫芦" in r["text"]]
    assert hit and hit[0]["importance"] == 0.8


def test_empty_remember_writes_nothing():
    before = len(S.recent("events", 50))
    out = judge.reflect_turn({}, _results(), "集镇小道", "你走了几步，没什么事。",
                             llm=_fake('{"remember":[]}', []))
    assert out == []
    assert len(S.recent("events", 50)) == before


def test_bad_json_returns_none_and_writes_nothing():
    before = len(S.recent("events", 50))
    out = judge.reflect_turn({}, _results(), "集镇小道", "有些回显",
                             llm=_fake("这不是 JSON", []))
    assert out is None
    assert len(S.recent("events", 50)) == before


def test_at_most_three_and_skip_invalid():
    payload = json.dumps({"remember": [
        {"text": "a" * 200, "importance": 0.5},          # 太长，跳过
        {"text": "记住第一件事", "importance": 0.5},
        {"text": "记住第二件事", "importance": 2.0},           # 越界截到 1.0
        {"text": "记住第三件事", "importance": 0.4},
        {"text": "记住第四件事", "importance": 0.4}]}, ensure_ascii=False)
    out = judge.reflect_turn({}, _results(), "某处", "有些回显，足够长了。", llm=_fake(payload, []))
    assert len(out) == 3
    assert [x["text"] for x in out] == ["记住第一件事", "记住第二件事", "记住第三件事"]
    assert out[1]["importance"] == 1.0


def test_llm_can_learn_a_working_action():
    payload = json.dumps({"remember": [], "learn": [
        {"cmd": "buy shaodaozi", "works": True,
         "lesson": "酒铺买酒喝能补水，渴了可以先买", "confidence": 0.9}]}, ensure_ascii=False)
    out = judge.reflect_turn({}, [{"cmd": "buy shaodaozi", "known": True, "ok": True}],
                             "酒铺", "你买下了一壶烧刀子，喝了几口清水。",
                             llm=_fake(payload, []))
    sk = S.query("skills", "shaodaozi", k=5)
    assert any(r["text"] == "buy shaodaozi" for r in sk), sk
    ls = S.query("lessons", "酒铺买酒喝", k=5)
    assert ls, "有教训时应写 lessons"


def test_learn_without_cmd_skipped():
    payload = json.dumps({"remember": [], "learn": [{"works": True, "lesson": "空命令"}]},
                         ensure_ascii=False)
    out = judge.reflect_turn({}, _results(), "某处", "有些回显，足够长了。", llm=_fake(payload, []))
    assert out == []


if __name__ == "__main__":
    test_llm_decides_what_to_remember()
    test_empty_remember_writes_nothing()
    test_bad_json_returns_none_and_writes_nothing()
    test_at_most_three_and_skip_invalid()
    test_llm_can_learn_a_working_action()
    test_learn_without_cmd_skipped()
    print("memory judge tests ok")
