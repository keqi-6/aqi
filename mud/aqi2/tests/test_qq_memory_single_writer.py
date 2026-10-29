"""QQ 普通记忆只能由 reflect_chat（LLM）写；不随每条消息机械写 events。

架构：bus = 证据流；events(world=qq) = LLM 判断后的记忆（单一写者）。
"""
import os

P = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                 "astrbot_plugin_persona_live", "main.py")


def _src():
    return open(P, encoding="utf-8").read()


def test_no_mechanical_remember_event():
    assert "remember_event" not in _src(), "record_msg/capture_intent 不应再机械写记忆"


def test_reflect_chat_is_the_writer():
    assert "reflect_chat" in _src()


if __name__ == "__main__":
    test_no_mechanical_remember_event()
    test_reflect_chat_is_the_writer()
    print("qq memory single writer tests ok")
