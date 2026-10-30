"""OPS-1：svc.start 对“进程在、身体死”要 restart，不能 already running。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import svc


def test_no_pid_start():
    assert svc.cli_state([], False, None) == "start"


def test_body_dead_restart():
    assert svc.cli_state([10486], False, 999) == "restart"


def test_body_alive_running():
    assert svc.cli_state([10486], True, 999) == "running"


def test_booting_is_left_alone():
    assert svc.cli_state([10486], False, 5) == "starting"


def test_two_bodies_manual():
    assert svc.cli_state([1, 2], False, 999) == "manual"


if __name__ == "__main__":
    test_no_pid_start()
    test_body_dead_restart()
    test_body_alive_running()
    test_booting_is_left_alone()
    test_two_bodies_manual()
    print("svc cli start tests ok")
