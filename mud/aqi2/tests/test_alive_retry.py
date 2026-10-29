"""P1.4b：瞬时空回显重试一次，但绝不把空回显当成功。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli


def test_alive_retries_once_on_empty():
    calls = []
    old = cli.send

    def fake(cmd, timeout=0, persist=True):
        calls.append(cmd)
        if len(calls) == 1:
            return {"raw": "", "parsed": {}, "error": ""}
        return {"raw": "尚武堂\n> ", "parsed": {"room": "尚武堂"}, "error": ""}

    cli.send = fake
    try:
        r = cli.alive(timeout=1)
        assert r["ok"] is True and r["room"] == "尚武堂", r
        assert len(calls) == 2, calls
    finally:
        cli.send = old


def test_alive_twice_empty_still_fails():
    calls = []
    old = cli.send

    def fake(cmd, timeout=0, persist=True):
        calls.append(cmd)
        return {"raw": "", "parsed": {}, "error": ""}

    cli.send = fake
    try:
        r = cli.alive(timeout=1)
        assert r["ok"] is False and r["reason"] == "empty_raw", r
        assert len(calls) == 2, calls
    finally:
        cli.send = old


if __name__ == "__main__":
    test_alive_retries_once_on_empty()
    test_alive_twice_empty_still_fails()
    print("alive retry tests ok")


def test_alive_retries_once_on_body_disconnected():
    calls = []
    old = cli.send

    def fake(cmd, timeout=0, persist=True):
        calls.append(cmd)
        if len(calls) == 1:
            return {"error": "body_disconnected", "transport": {"state": "disconnected"}}
        return {"raw": "铁匠铺\n> ", "parsed": {"room": "铁匠铺"}, "error": ""}

    cli.send = fake
    try:
        r = cli.alive(timeout=1)
        assert r["ok"] is True and r["room"] == "铁匠铺", r
        assert len(calls) == 2, calls
    finally:
        cli.send = old
