"""M20b：登录未完成必须丢弃半连接，下一次走全新 TCP，而不是在旧会话上重试。

真实现场（2026-10-30 16:55/17:14）：
- cli_brain preflight 报 `MUD 登录未完成`，同一时刻下一次 `cli.alive` 又能回房间；
- 原因是 login() 失败后 connected/logged_in 半开：下一次 send() 仍在旧连接上
  等登录提示，甚至把账号密码发进已经进游戏的回显。
- 参考 systemd service_enter_dead（失败进入 dead，下一次重新 start）、
  gunicorn arbiter reap_workers/manage_workers（worker 失败要收尸再补）。
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import transport


def _fake_mud_dir():
    """自带凭据：CI 上没有 `mud_creds.json`（gitignored），测试不能依赖本地文件。

    本测试要验的是「登录未完成时丢弃半连接」，必须先过掉凭据检查那一步。
    """
    d = tempfile.mkdtemp(prefix="aqi-creds-")
    with open(os.path.join(d, "_creds.json"), "w", encoding="utf-8") as f:
        json.dump({"english": "test", "password": "test"}, f)
    return d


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
    old_mud = os.environ.get("AQI_MUD")
    os.environ["AQI_MUD"] = _fake_mud_dir()
    try:
        try:
            c.login()
        except RuntimeError as e:
            assert "MUD 登录未完成" in str(e), e
        else:
            raise AssertionError("登录未完成必须抛 RuntimeError")
    finally:
        if old_mud is None:
            os.environ.pop("AQI_MUD", None)
        else:
            os.environ["AQI_MUD"] = old_mud
    assert c.connected is False, "失败后必须丢弃旧连接"
    assert c.logged_in is False


if __name__ == "__main__":
    test_login_failure_drops_half_open_connection()
    print("login recovery tests ok")
