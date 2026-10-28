"""P1：CLI 身体只允许一个实例（flock 生命周期锁）。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import cli_service


def test_second_instance_cannot_lock():
    path = tempfile.mktemp()
    fd1 = cli_service.acquire_lock(path)
    assert fd1 is not None
    fd2 = cli_service.acquire_lock(path)
    assert fd2 is None, "第二个实例必须拿不到锁"
    cli_service.release_lock(fd1)
    fd3 = cli_service.acquire_lock(path)
    assert fd3 is not None, "释放后应可重新获取"
    cli_service.release_lock(fd3)
    os.unlink(path)


if __name__ == "__main__":
    test_second_instance_cannot_lock()
    print("cli service lock tests ok")
