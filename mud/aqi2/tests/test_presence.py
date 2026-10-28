"""PRESENCE：常驻状态单一判定，不伪造在线。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core.presence import compute


def test_online_requires_body_daemon_fresh():
    p = compute(body_ok=True, daemon_ok=True, cycle_age_s=120, qq_ok=True, room="尚武堂")
    assert p["state"] == "online", p
    assert p["room"] == "尚武堂"


def test_stale_heartbeat_is_partial():
    p = compute(body_ok=True, daemon_ok=True, cycle_age_s=3600)
    assert p["state"] == "partial", p


def test_missing_body_is_partial():
    p = compute(body_ok=False, daemon_ok=True, cycle_age_s=60)
    assert p["state"] == "partial", p


def test_all_missing_is_offline():
    p = compute(body_ok=False, daemon_ok=False, cycle_age_s=None)
    assert p["state"] == "offline", p


if __name__ == "__main__":
    test_online_requires_body_daemon_fresh()
    test_stale_heartbeat_is_partial()
    test_missing_body_is_partial()
    test_all_missing_is_offline()
    print("presence tests ok")
