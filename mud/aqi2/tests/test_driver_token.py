"""T5b：lease token 是写命令的唯一凭据。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-t5b-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-t5b-data-"))
os.environ.setdefault("AQI_DRIVER_LOCK",
                      os.path.join(tempfile.mkdtemp(prefix="aqi-t5b-lock-"), "driver.lock"))
os.environ.setdefault("AQI_DRIVER_TOKEN_FILE",
                      os.path.join(tempfile.mkdtemp(prefix="aqi-t5b-tok-"), "driver.token"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import driver


def test_token_lifecycle():
    old = driver.PATH
    driver.PATH = os.path.join(tempfile.mkdtemp(), "driver.lock")
    try:
        lease = driver.acquire()
        assert lease and lease.token
        assert driver.current_token() == lease.token
        assert driver.held()
        other = driver.acquire()
        assert other is None
        lease.release()
        assert driver.current_token() == ""
        assert not driver.held()
    finally:
        driver.PATH = old


if __name__ == "__main__":
    test_token_lifecycle()
    print("driver token tests ok")
