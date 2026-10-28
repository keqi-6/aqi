"""P3-F2b：每批 brain 写预算差，不改变返回值。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli_brain


def test_record_batch(tmp_path=None):
    import tempfile, json
    p = os.path.join(tempfile.mkdtemp(), "budget.jsonl")
    old = cli_brain._BUDGET_LOG
    cli_brain._BUDGET_LOG = p
    try:
        cli_brain._record_batch({"total": 0.50, "game": 0.20}, {"total": 0.53, "game": 0.22}, 3, None)
        row = json.loads(open(p, encoding="utf-8").read().strip())
        assert row["steps"] == 3 and row["rc"] == 0, row
        assert abs(row["delta_total"] - 0.03) < 1e-9, row
        assert abs(row["delta_game"] - 0.02) < 1e-9, row
    finally:
        cli_brain._BUDGET_LOG = old


if __name__ == "__main__":
    test_record_batch()
    print("budget round tests ok")
