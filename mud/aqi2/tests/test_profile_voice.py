"""VOICE：私聊样例不进群风格。"""
import json, os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-profile-"))
import bus
from aqi.social import style


def _with_bus(fn):
    old = bus.BUS
    p = tempfile.mktemp(prefix="aqi-style-")
    bus.BUS = p
    try:
        return fn(p)
    finally:
        bus.BUS = old
        try: os.unlink(p)
        except OSError: pass


def test_private_out_not_used_as_group_style():
    def go(p):
        with open(p, "w") as f:
            for r in [
                {"source": "qq", "kind": "out", "text": "群里的话", "visibility": "public", "ts": time.time()},
                {"source": "qq", "kind": "out", "text": "私聊的话", "visibility": "private", "ts": time.time()},
            ]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        ex = style.recent_own(3)
        assert "群里的话" in ex, ex
        assert "私聊的话" not in ex, ex
    _with_bus(go)


if __name__ == "__main__":
    test_private_out_not_used_as_group_style()
    print("voice tests ok")
