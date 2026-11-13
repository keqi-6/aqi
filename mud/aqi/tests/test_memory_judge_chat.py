"""QQ 记忆也由 LLM 判断；可见性由调用方决定。"""
import os, sys, tempfile, json
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-chatj-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-chatj-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.memory import judge
from aqi.core import store as S


def _fake(payload, calls):
    def f(system, user, temp=0.3, max_tokens=300, module="", **kw):
        calls.append(module)
        return payload
    return f


def test_llm_writes_private_chat_memory():
    calls = []
    payload = json.dumps({"remember": [
        {"text": "白某姓白说他自己在做显卡驱动，最近很忙", "kind": "person",
         "importance": 0.4, "why": "以后可以问他"}]}, ensure_ascii=False)
    out = judge.reflect_chat(["蓝鱼: 在干嘛", "我: 在游戏里找水", "白某姓白: 弄完再打开"],
                             group="private:10001", private=True, llm=_fake(payload, calls))
    assert calls == ["memory_judge_chat"]
    assert len(out) == 1 and out[0]["visibility"] == "private"
    rows = S.query("events", "显卡驱动", k=5, world="qq")
    assert rows and rows[0]["text"].startswith("白某姓白")
    assert (S.get(rows[0]["id"]) or {}).get("meta", {}).get("visibility") == "private"


def test_chat_empty_remember_writes_nothing():
    before = len(S.recent("events", 50))
    out = judge.reflect_chat(["甲: 哈哈", "乙: 笑死"], llm=_fake('{"remember":[]}', []))
    assert out == []
    assert len(S.recent("events", 50)) == before


def test_chat_bad_json_returns_none():
    out = judge.reflect_chat(["甲: 你好"], llm=_fake("oops", []))
    assert out is None


if __name__ == "__main__":
    test_llm_writes_private_chat_memory()
    test_chat_empty_remember_writes_nothing()
    test_chat_bad_json_returns_none()
    print("memory judge chat tests ok")
