"""M20b：登录未完成必须丢弃半连接，下一次走全新 TCP，而不是在旧会话上重试。

真实现场（2026-10-30 16:55/17:14）：
- cli_brain preflight 报 `MUD 登录未完成`，同一时刻下一次 `cli.alive` 又能回房间；
- 原因是 login() 失败后 connected/logged_in 半开：下一次 send() 仍在旧连接上
  等登录提示，甚至把账号密码发进已经进游戏的回显。
- 参考 systemd service_enter_dead（失败进入 dead，下一次重新 start）、
  gunicorn arbiter reap_workers/manage_workers（worker 失败要收尸再补）。
"""
import os
import sys
from unittest.mock import mock_open, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.transport import mud as transport


def _dead_cli():
    c = transport.MudCLI(login=True)
    c.connected = True
    c.logged_in = False
    c.buf = ""
    c.sock = None
    c.connect = lambda *a, **k: None
    c.read_until = lambda *a, **k: ""
    c.read_prompt = lambda *a, **k: ""
    c._send_raw = lambda *a, **k: None
    return c


def test_login_failure_drops_half_open_connection():
    c = _dead_cli()
    # AQI-LIFE-20261102：只模拟传输仍会读取真实凭据；使用模块级替身，
    # 让本例稳定测试“登录无房间回显”，而非“本机有没有账号”。
    credentials = mock_open(read_data='{"english":"test-player","password":"test-only"}')
    with patch.object(transport, "open", credentials, create=True):
        try:
            c.login()
        except RuntimeError as e:
            assert "MUD 登录未完成" in str(e), e
        else:
            raise AssertionError("登录未完成必须抛 RuntimeError")
    assert c.connected is False, "失败后必须丢弃旧连接"
    assert c.logged_in is False


if __name__ == "__main__":
    test_login_failure_drops_half_open_connection()
    print("login recovery tests ok")
