"""P4-A：服务层必须把断线回成 body_disconnected，而不是空 raw。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.cli_service import _disconnect_response
from aqi.transport.mud import BodyDisconnected


class _Fake:
    def health(self):
        return {"state": "disconnected", "connected": False, "logged_in": False}


def test_disconnect_response_is_explicit():
    r = _disconnect_response(_Fake(), "look", BodyDisconnected("send: BrokenPipeError"))
    assert r["error"] == "body_disconnected"
    assert r["cmd"] == "look"
    assert r["persisted"] is False
    assert r["transport"]["state"] == "disconnected"
    assert r["action"]["ok"] is False
    assert r["action"]["known"] is False


if __name__ == "__main__":
    test_disconnect_response_is_explicit()
    print("cli service disconnect tests ok")
