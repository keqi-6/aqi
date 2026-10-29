"""QQ 消息到达 → 请求提前醒一轮（节流由 daemon/wake 负责）。"""
import os

P = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                 "astrbot_plugin_persona_live", "main.py")


def test_qq_message_requests_wake():
    src = open(P, encoding="utf-8").read()
    assert "import wake as _wakeqq" in src
    assert '_wakeqq.request("qq")' in src


if __name__ == "__main__":
    test_qq_message_requests_wake()
    print("qq wake tests ok")
