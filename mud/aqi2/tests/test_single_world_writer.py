"""P1：world 只允许一个写者；手动/探针/主动说话不得写 world。"""
import inspect
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli, cli_service

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def test_cli_default_is_readonly():
    assert inspect.signature(cli.send).parameters["persist"].default is False


def test_service_ignores_persist_request():
    assert cli_service._effective_persist({"persist": True, "parse": True}) is False
    assert cli_service._effective_persist({"persist": False}) is False


def test_service_has_no_persist_writer():
    src = open(os.path.join(ROOT, "aqi2", "cli_service.py"), encoding="utf-8").read()
    assert "persist.record(" not in src, "服务端仍在写 world"
    assert "from aqi2 import persist, learn" not in src, "服务端仍持有持久化/学习写入口"


def test_spont_does_not_write_world():
    src = open(os.path.join(ROOT, "spontaneous.py"), encoding="utf-8").read()
    assert 'runtime.update("world"' not in src, "主动说话仍在写 world"
    assert "last_proactive_ts" not in src, "主动说话仍用 world 键"
    assert 'runtime.update("proactive"' in src, "主动说话没有独立运行态"


def test_brain_does_not_merge_proactive_world_key():
    src = open(os.path.join(ROOT, "brain.py"), encoding="utf-8").read()
    assert "last_proactive_ts" not in src, "brain 仍在 world 里合并主动说话时间"


if __name__ == "__main__":
    test_cli_default_is_readonly()
    test_service_ignores_persist_request()
    test_service_has_no_persist_writer()
    test_spont_does_not_write_world()
    test_brain_does_not_merge_proactive_world_key()
    print("single world writer tests ok")
