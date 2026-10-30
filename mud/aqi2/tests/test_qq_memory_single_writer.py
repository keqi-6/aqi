"""QQ 普通记忆只能由 reflect_chat（LLM）写；不随每条消息机械写 events。

架构：bus = 证据流；events(world=qq) = LLM 判断后的记忆（单一写者）。

历史：旧的断言只看源码里有没有 "reflect_chat" 这个字符串，于是
persona_live:778 因函数内 `import threading` 遮蔽而永远抛 UnboundLocalError
（整段写入死掉 19 小时）仍然「测试通过」。这里改成断言**调用形态**：
调用点必须走 judge.reflect_chat_async，不允许在钩子里自己起线程调 reflect_chat。
作用域守卫见 test_no_local_import_shadow.py。
"""
import os

P = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                 "astrbot_plugin_persona_live", "main.py")


def _src():
    return open(P, encoding="utf-8").read()


def test_no_mechanical_remember_event():
    assert "remember_event" not in _src(), "record_msg/capture_intent 不应再机械写记忆"


def test_call_site_uses_async_helper():
    src = _src()
    assert "reflect_chat_async" in src, "必须走 judge.reflect_chat_async"
    assert "threading.Thread(target=_mj.reflect_chat" not in src, "不要在钩子里自己起线程"
    assert "daemon=True).start()\n" in src, "其它后台任务（objectives/commitments）仍在线程里"


if __name__ == "__main__":
    test_no_mechanical_remember_event()
    test_call_site_uses_async_helper()
    print("qq memory single writer tests ok")
