"""Driver lease：同一时刻只允许一个驱动者。"""
import os, tempfile, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import driver


def test_one_lease_only():
    p = os.path.join(tempfile.mkdtemp(), "driver.lock")
    a = driver.acquire(p)
    assert a is not None
    assert driver.held(p)
    b = driver.acquire(p)
    assert b is None
    a.release()
    assert not driver.held(p)
    c = driver.acquire(p)
    assert c is not None
    c.release()


if __name__ == "__main__":
    test_one_lease_only()
    print("driver tests ok")
