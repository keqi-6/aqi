"""T6b：cycle state 的 no_state/bad/false/stale/true 五分支。"""
import json, os, sys, tempfile, time
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-t6b-runtime-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import presence


def _write(d):
    p = tempfile.mktemp(prefix="cycle-", suffix=".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f)
    return p


def test_cycle_state_branches():
    assert presence.cycle_state("/no/such/state")["ok"] is False
    p = tempfile.mktemp(prefix="cycle-bad-", suffix=".json")
    open(p, "w").write("{bad")
    assert presence.cycle_state(p)["reason"].startswith("bad_state")
    now = time.time()
    assert presence.cycle_state(_write({"ts": now, "ok": True}), now=now)["ok"] is True
    assert presence.cycle_state(_write({"ts": now, "ok": False, "reason": "budget"}), now=now)["ok"] is False
    assert presence.cycle_state(_write({"ts": now - 9999, "ok": True}), now=now)["ok"] is False


if __name__ == "__main__":
    test_cycle_state_branches()
    print("cycle state tests ok")
