"""运维可观测：CLI 子进程日志路径 / 启动标记 / 最后错误。"""
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import svc


def test_log_path():
    p = svc.log_path("cli")
    assert p.endswith("aqi_svc_cli.log"), p
    assert p.startswith("/tmp/"), p


def test_start_marker_has_time_and_name():
    m = svc.start_marker("cli")
    assert "start cli" in m, m
    assert m.startswith("["), m


def test_start_age_from_log():
    p = os.path.join(tempfile.mkdtemp(), "x.log")
    import time as _t
    now = _t.time()
    ts = _t.strftime("%Y-%m-%d %H:%M:%S", _t.localtime(now - 600))
    open(p, "w", encoding="utf-8").write(
        f"[{ts}] start cli\n"
        "body_disconnected\n")
    age = svc.start_age(p, now=now)
    assert 598 <= age <= 602, age
    assert svc.start_age("/no/such/file") is None


def test_last_error_traceback():
    p = os.path.join(tempfile.mkdtemp(), "x.log")
    open(p, "w", encoding="utf-8").write(
        "[2026-10-29 18:00:00] start cli\n"
        "Traceback (most recent call last):\n"
        "  File \"a.py\", line 1\n"
        "RuntimeError: MUD 登录未完成\n"
        "body_disconnected cmd='look'\n")
    e = svc.last_error(p)
    assert "RuntimeError: MUD 登录未完成" in e, e


def test_last_error_plain_error():
    p = os.path.join(tempfile.mkdtemp(), "x.log")
    open(p, "w", encoding="utf-8").write(
        "[2026-10-29 18:00:00] start cli\n"
        "body_disconnected cmd='look': peer closed\n")
    e = svc.last_error(p)
    assert "body_disconnected" in e, e


def test_last_error_empty():
    p = os.path.join(tempfile.mkdtemp(), "x.log")
    assert svc.last_error(p) == ""
    assert svc.last_error("/no/such/file") == ""


if __name__ == "__main__":
    test_log_path()
    test_start_marker_has_time_and_name()
    test_start_age_from_log()
    test_last_error_traceback()
    test_last_error_plain_error()
    test_last_error_empty()
    print("svc log tests ok")
