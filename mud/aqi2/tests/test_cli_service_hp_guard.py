"""T1b：hp 2 秒窗口必须在唯一身体（cli_service）上全局生效。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli_service


def test_hp_guard_global():
    allow, t0 = cli_service.hp_guard("hp", 0.0, 100.0)
    assert allow and t0 == 100.0
    allow, t1 = cli_service.hp_guard("hp", 100.0, 101.0)
    assert not allow and t1 == 100.0
    allow, t2 = cli_service.hp_guard("hp", 100.0, 102.1)
    assert allow and t2 == 102.1
    allow, t3 = cli_service.hp_guard("look", 100.0, 101.0)
    assert allow and t3 == 100.0


if __name__ == "__main__":
    test_hp_guard_global()
    print("cli service hp guard tests ok")
