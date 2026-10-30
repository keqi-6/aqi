"""M20c：svc.start 对已存在的非 cli 服务必须 no-op，避免 inner 双进程。

真实现场（2026-10-30 17:03）：inner 未运行，boot_all/watchdog 都没启动它；
但如果守护脚本直接调 `svc.py start inner`，旧 start() 只对 cli 做存在性判断，
会在已有 inner 时再起一个，形成双写。
参考：systemd service_enter_start（已有 active 不重复 start）、
gunicorn arbiter manage_workers（存活 worker 不重复补）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import svc


def _patch(find_hits):
    old = (svc.find, svc.subprocess.Popen, svc.time.sleep)
    calls = []

    class FakeP:
        pass

    svc.find = lambda name: list(find_hits)
    svc.subprocess.Popen = lambda *a, **k: (calls.append(a), FakeP())[1]
    svc.time.sleep = lambda s: None
    return old, calls


def test_start_existing_service_is_noop():
    old, calls = _patch([12345])
    try:
        svc.start("inner")
    finally:
        svc.find, svc.subprocess.Popen, svc.time.sleep = old
    assert calls == [], calls


def test_start_absent_service_spawns_once():
    old, calls = _patch([])
    try:
        svc.start("inner")
    finally:
        svc.find, svc.subprocess.Popen, svc.time.sleep = old
    assert len(calls) == 1, calls


if __name__ == "__main__":
    test_start_existing_service_is_noop()
    test_start_absent_service_spawns_once()
    print("svc start guard tests ok")
