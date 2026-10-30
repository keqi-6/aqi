"""P3 adapter：现有 brain/turn 用 CLI socket 作为身体，不新开连接。"""
import os, sys, tempfile
os.environ.setdefault("AQI_DRIVER_LOCK",
                      os.path.join(tempfile.mkdtemp(prefix="aqi-p3a-lock-"), "driver.lock"))
os.environ.setdefault("AQI_DRIVER_TOKEN_FILE",
                      os.path.join(tempfile.mkdtemp(prefix="aqi-p3a-tok-"), "driver.token"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli_body, cli_brain


def test_cliclient_returns_raw():
    from aqi2 import cli
    old = cli.send
    cli.send = lambda cmd, timeout=20, persist=True, token=None, parse=True: {"raw": "R:" + cmd, "error": ""}
    try:
        c = cli_body.CLIClient()
        assert c.send("look") == "R:look"
    finally:
        cli.send = old


def test_cliclient_raises_on_error():
    from aqi2 import cli
    old = cli.send
    cli.send = lambda cmd, timeout=20, persist=True, token=None, parse=True: {"raw": "", "error": "boom"}
    try:
        c = cli_body.CLIClient()
        try:
            c.send("look")
            assert False, "should raise"
        except RuntimeError:
            pass
    finally:
        cli.send = old


def test_cliclient_disables_service_persist():
    from aqi2 import cli
    old = cli.send
    seen = {}
    def fake(cmd, timeout=20, persist=True, token=None, parse=True):
        seen["persist"] = persist
        return {"raw": "ok", "error": ""}
    cli.send = fake
    try:
        cli_body.CLIClient().send("look")
        assert seen["persist"] is False
    finally:
        cli.send = old


def test_cli_service_persist_flag():
    from aqi2 import cli_service
    assert cli_service._persist_requested({}) is True
    assert cli_service._persist_requested({"persist": False}) is False


def test_runner_refuses_when_driver_busy():
    import tempfile
    from aqi.core import driver
    old = driver.PATH
    old_budget, old_service = cli_brain._budget_ok, cli_brain._service_ok
    driver.PATH = os.path.join(tempfile.mkdtemp(), "driver.lock")
    cli_brain._budget_ok = lambda: True
    cli_brain._service_ok = lambda: True
    lease = driver.acquire()
    try:
        assert cli_brain.run(1) == 2
    finally:
        lease.release()
        driver.PATH = old
        cli_brain._budget_ok, cli_brain._service_ok = old_budget, old_service


def test_service_driver_busy_helper():
    import tempfile
    from aqi.core import driver
    from aqi2 import cli_service
    old = driver.PATH
    driver.PATH = os.path.join(tempfile.mkdtemp(), "driver.lock")
    lease = driver.acquire()
    try:
        assert cli_service._driver_busy({}) is True
        assert cli_service._driver_busy({"persist": False, "cmd": "look"}) is False
        assert cli_service._driver_busy({"persist": False, "cmd": "fill hulu"}) is True
        tok = driver.current_token()
        assert cli_service._driver_reject({"cmd": "fill hulu", "token": tok}) == ""
        assert cli_service._driver_reject({"cmd": "fill hulu"}) == "driver_busy"
    finally:
        lease.release()
        driver.PATH = old


def test_clibody_uses_cli_client():
    b = cli_body.CLIBody()
    assert isinstance(b._cli, cli_body.CLIClient)


def test_runner_injects_body():
    import brain
    old_main, old_body = brain.main, brain.BODY
    old_service, old_budget = cli_brain._service_ok, cli_brain._budget_ok
    # 测试不得写生产账本：_record_batch 默认写 mud/budget_rounds.jsonl
    old_blog = cli_brain._BUDGET_LOG
    blog = os.path.join(tempfile.mkdtemp(prefix="aqi-runlog-"), "budget.jsonl")
    cli_brain._BUDGET_LOG = blog
    from aqi.core import driver
    old_path = driver.PATH
    driver.PATH = os.path.join(tempfile.mkdtemp(), "driver.lock")
    seen = {}
    def fake_main(steps):
        seen["body"] = brain.BODY
        return 0
    brain.main = fake_main
    cli_brain._service_ok = lambda: True
    cli_brain._budget_ok = lambda: True
    try:
        cli_brain.run(1)
        assert isinstance(seen["body"], cli_body.CLIBody)
        # 批次账要落到临时文件，且不碰生产账本
        assert os.path.exists(blog), "run() 应写批次账（写到了临时文件）"
        import json as _json
        row = _json.loads(open(blog, encoding="utf-8").read().strip().splitlines()[-1])
        assert row["steps"] == 1 and row["delta_game"] == 0.0, row
    finally:
        brain.main, brain.BODY = old_main, old_body
        cli_brain._service_ok, cli_brain._budget_ok = old_service, old_budget
        cli_brain._BUDGET_LOG = old_blog
        driver.PATH = old_path


if __name__ == "__main__":
    test_cliclient_returns_raw(); test_cliclient_raises_on_error()
    test_cliclient_disables_service_persist(); test_cli_service_persist_flag()
    test_runner_refuses_when_driver_busy(); test_service_driver_busy_helper()
    test_clibody_uses_cli_client(); test_runner_injects_body()
    print("cli body tests ok")
