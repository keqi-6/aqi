"""P6：watchdog 决策必须是纯函数，且有冷却/上限/brain 保护。"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import watchdog, procs


def test_needs_two_consecutive_failures():
    assert watchdog.decide(1000, 1, 0, [], False, [1]) == ""


def test_no_restart_while_brain_running():
    assert watchdog.decide(1000, 5, 0, [], True, [1]) == ""


def test_start_if_no_pid_restart_if_one():
    assert watchdog.decide(1000, 2, 0, [], False, []) == "start"
    assert watchdog.decide(1000, 2, 0, [], False, [123]) == "restart"


def test_cooldown_and_hourly_cap():
    assert watchdog.decide(1000, 2, 999 - 100, [], False, [1]) == ""
    assert watchdog.decide(100, 2, 0, [1, 2, 3], False, [1]) == ""


def test_procs_ignores_shell_command_text():
    p = subprocess.Popen(["bash", "-c", "echo /opt/qqbot/mud/aqi2/cli_service.py; cat"],
                         stdin=subprocess.PIPE)
    try:
        assert p.pid not in procs.cli_pids(), p.pid
    finally:
        p.kill(); p.wait()


def test_start_ignores_cooldown():
    assert watchdog.decide(1000, 2, 999, [], False, []) == "start"


def test_more_than_one_pid_never_auto():
    assert watchdog.decide(1000, 5, 0, [], False, [1, 2]) == ""


if __name__ == "__main__":
    test_needs_two_consecutive_failures()
    test_no_restart_while_brain_running()
    test_start_if_no_pid_restart_if_one()
    test_procs_ignores_shell_command_text()
    test_cooldown_and_hourly_cap()
    test_start_ignores_cooldown()
    test_more_than_one_pid_never_auto()
    print("watchdog tests ok")
