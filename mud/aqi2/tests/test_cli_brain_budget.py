"""P3-F2：cli_brain 在超预算时不启动 brain。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli_brain


def test_budget_guard_blocks():
    called = []
    old_ok, old_main, old_acq = cli_brain._budget_ok, cli_brain.brain.main, cli_brain.driver.acquire
    old_service = cli_brain._service_ok
    cli_brain._service_ok = lambda: True
    cli_brain._budget_ok = lambda: False
    cli_brain.brain.main = lambda n: called.append(n) or 0
    cli_brain.driver.acquire = lambda: None
    try:
        assert cli_brain.run(1) == 3
        assert called == []
    finally:
        cli_brain._budget_ok, cli_brain.brain.main, cli_brain.driver.acquire = old_ok, old_main, old_acq
        cli_brain._service_ok = old_service


if __name__ == "__main__":
    test_budget_guard_blocks()
    print("cli brain budget tests ok")
