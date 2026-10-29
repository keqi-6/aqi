"""live 驱动不跑第二套解析：协议带 parse=False，服务端跳过 aqi2.observe.parse。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-ps-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-ps-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli, cli_body, cli_service


def test_parse_requested_default_true():
    assert cli_service._parse_requested({}) is True
    assert cli_service._parse_requested({"parse": False}) is False


def test_cliclient_sends_parse_false():
    seen = {}
    old = cli.send

    def fake(cmd, timeout=20, persist=True, token=None, parse=True):
        seen.update(cmd=cmd, persist=persist, parse=parse)
        return {"raw": "ok", "error": ""}

    cli.send = fake
    try:
        cli_body.CLIClient().send("look")
    finally:
        cli.send = old
    assert seen["parse"] is False and seen["persist"] is False


def test_persist_requires_parse():
    # 跳过解析就没有 Observation 可持久化；服务端不能静默写半个 world
    assert cli_service._persist_requested({"persist": True, "parse": False}) is True
    assert cli_service._effective_persist({"persist": True, "parse": False}) is False


if __name__ == "__main__":
    test_parse_requested_default_true()
    test_cliclient_sends_parse_false()
    test_persist_requires_parse()
    print("cli parse switch tests ok")
