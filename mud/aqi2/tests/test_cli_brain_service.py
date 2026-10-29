"""P3-F3：CLI service 不可用时 cli_brain 明确拒绝，不启动 brain。"""
import os, sys, tempfile
os.environ.setdefault("AQI_DRIVER_LOCK",
                      os.path.join(tempfile.mkdtemp(prefix="aqi-p3f-lock-"), "driver.lock"))
os.environ.setdefault("AQI_DRIVER_TOKEN_FILE",
                      os.path.join(tempfile.mkdtemp(prefix="aqi-p3f-tok-"), "driver.token"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli_brain


def test_service_gate_blocks():
    called = []
    from aqi.core import driver
    old_path = driver.PATH
    driver.PATH = os.path.join(tempfile.mkdtemp(), "driver.lock")
    old_ok, old_main, old_budget = cli_brain._service_ok, cli_brain.brain.main, cli_brain._budget_ok
    cli_brain._service_ok = lambda: False
    cli_brain._budget_ok = lambda: True
    cli_brain.brain.main = lambda n: called.append(n) or 0
    try:
        assert cli_brain.run(1) == 4
        assert called == []
    finally:
        cli_brain._service_ok, cli_brain.brain.main, cli_brain._budget_ok = old_ok, old_main, old_budget
        driver.PATH = old_path


def _with_send(reply, fn):
    from aqi2 import cli
    old = cli.send
    cli.send = lambda *a, **k: reply
    try:
        return fn()
    finally:
        cli.send = old


def test_service_gate_rejects_empty_raw():
    """空回显不是可用身体；不能只看 error。"""
    assert _with_send({"raw": "", "parsed": {}, "error": ""}, cli_brain._service_ok) is False


def test_service_gate_rejects_partial_raw():
    """只有聊天/desc、没有 room 的回显不是可用身体。"""
    assert _with_send({"raw": "【谣言】某事\n> ",
                       "parsed": {"desc": "【谣言】某事"}, "error": ""},
                      cli_brain._service_ok) is False


def test_service_gate_accepts_room():
    assert _with_send({"raw": "柳秀山庄正厅\n> ",
                       "parsed": {"room": "柳秀山庄正厅"}, "error": ""},
                      cli_brain._service_ok) is True


if __name__ == "__main__":
    test_service_gate_blocks()
    test_service_gate_rejects_empty_raw()
    test_service_gate_rejects_partial_raw()
    test_service_gate_accepts_room()
    print("cli brain service tests ok")
