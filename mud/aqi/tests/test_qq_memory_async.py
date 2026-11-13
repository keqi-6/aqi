"""M2：QQ 对话记忆必须由「异步写者」真的写进去；并禁止「函数内后置 import 遮蔽」这类死代码。

来源：用户 10-28 04:05「qq 侧对自己状态的记忆与游戏内不相符」；10-29 06:11「记忆层要有 LLM 参与判断」。
现场：persona_live:778 用 `threading`，但 816 行才在函数内 import → UnboundLocalError 被
      `except Exception: pass` 吞掉（字节码 LOAD_FAST_CHECK）。
参考：pyflakes@5324946 checker.py:1021（作用域绑定分析）；
      AstrBot@4.29.3 star_manager.py:1435（钩子 await，阻塞活必须离开事件循环）。
"""
import os
import sys
import tempfile
import json

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-mem-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-mem-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.memory import judge
from aqi.core import store as S


def _fake(payload, calls):
    def f(system, user, temp=0.3, max_tokens=300, module="", **kw):
        calls.append(module)
        return payload
    return f


def test_async_writer_actually_writes():
    """给一个同步可执行的 spawn，必须真的落库（而不是只把线程对象丢掉）。"""
    payload = json.dumps({"remember": [
        {"text": "柯祁说他一觉醒来把早八旷了", "kind": "person",
         "importance": 0.5, "why": "他的作息"}]}, ensure_ascii=False)
    calls = []
    ran = []

    def spawn(fn):
        ran.append(True)
        return fn()

    out = judge.reflect_chat_async(["柯祁.: 睡的不错，一觉醒来旷了早八"],
                                   group="private:1234567890", private=True,
                                   llm=_fake(payload, calls), spawn=spawn)
    assert ran == [True], ran
    assert calls == ["memory_judge_chat"], calls
    assert out and out[0]["visibility"] == "private", out
    rows = S.query("events", "旷了早八", k=5, world="qq")
    assert rows and "早八" in rows[0]["text"], rows


def test_async_writer_swallows_llm_failure():
    """LLM 挂了不能让发送流程崩，也不能写脏数据。"""
    def boom(*a, **k):
        raise RuntimeError("llm down")

    before = len(S.recent("events", 50, world="qq"))
    out = judge.reflect_chat_async(["甲: 你好"], llm=boom, spawn=lambda fn: fn())
    assert out is None
    assert len(S.recent("events", 50, world="qq")) == before


def test_backfill_can_tag_source_and_meta():
    """回填要能和日常记忆区分开：source + extra_meta 进库。"""
    payload = json.dumps({"remember": [
        {"text": "柯祁昨天说他要去看演唱会", "kind": "person", "importance": 0.5,
         "why": "他的行程"}]}, ensure_ascii=False)
    out = judge.reflect_chat(["柯祁.: 明天去上海"], group="private:1234567890", private=True,
                             llm=_fake(payload, []), source="backfill:bus",
                             extra_meta={"backfill": True, "observed_at": 1_700_000_000.0})
    assert out and out[0]["visibility"] == "private", out
    row = S.get(out[0]["id"])
    assert row["source"] == "backfill:bus", row["source"]
    assert row["meta"].get("backfill") is True, row["meta"]


def test_default_spawn_returns_a_thread():
    th = judge.reflect_chat_async(["甲: 你好"], llm=_fake('{"remember":[]}', []))
    assert hasattr(th, "join")
    th.join(5)


if __name__ == "__main__":
    test_async_writer_actually_writes()
    test_async_writer_swallows_llm_failure()
    test_backfill_can_tag_source_and_meta()
    test_default_spawn_returns_a_thread()
    print("qq memory async tests ok")
