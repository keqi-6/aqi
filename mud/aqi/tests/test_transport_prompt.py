"""OPS-1：没有 prompt 的超时不是成功；写命令不得重放。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.transport import mud as transport


def _fake(raw):
    c = transport.MudCLI(login=False)
    c.connected = True
    c.sock = object()
    calls = []

    def send_raw(line):
        calls.append(line)

    c._send_raw = send_raw
    c.read_prompt = lambda timeout: raw
    return c, calls


def test_no_prompt_is_failure_and_not_success():
    c, calls = _fake("只有聊天行\n")
    try:
        c.send("look")
        assert False, "没有 prompt 不应返回成功"
    except transport.BodyDisconnected:
        pass
    assert calls == ["look"], calls
    assert c.last_ok_at == 0, c.last_ok_at
    assert c.connected is False, "无 prompt 后应进入断线态"


def test_prompt_is_success():
    c, calls = _fake("集镇小道\n> ")
    assert c.send("look") == "集镇小道\n> "
    assert calls == ["look"]
    assert c.last_ok_at > 0
    assert c.connected is True


def test_pager_without_prompt_is_not_failure():
    c, _ = _fake("未完继续\n")
    assert c.send("help cmds") == "未完继续\n"
    assert c.connected is True


if __name__ == "__main__":
    test_no_prompt_is_failure_and_not_success()
    test_prompt_is_success()
    test_pager_without_prompt_is_not_failure()
    print("transport prompt tests ok")
