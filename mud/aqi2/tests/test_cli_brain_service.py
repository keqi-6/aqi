"""P3-F3：CLI service 不可用时 cli_brain 明确拒绝，不启动 brain。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli_brain


def test_service_gate_blocks():
    called = []
    old_ok, old_main, old_budget = cli_brain._service_ok, cli_brain.brain.main, cli_brain._budget_ok
    cli_brain._service_ok = lambda: False
    cli_brain._budget_ok = lambda: True
    cli_brain.brain.main = lambda n: called.append(n) or 0
    try:
        assert cli_brain.run(1) == 4
        assert called == []
    finally:
        cli_brain._service_ok, cli_brain.brain.main, cli_brain._budget_ok = old_ok, old_main, old_budget


if __name__ == "__main__":
    test_service_gate_blocks()
    print("cli brain service tests ok")
