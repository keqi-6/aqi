"""单驱动者租约：同一时刻只允许一个进程写 world / 驱动 MUD。

只做本地 advisory lock，不涉及业务；cli_brain 持锁，cli_service 在
persist=True 时拒绝直接命令，spontaneous 在持锁时跳过 world 写。
"""
import fcntl
import os

PATH = os.environ.get("AQI_DRIVER_LOCK", "/tmp/aqi_driver.lock")


class Lease:
    def __init__(self, fd, path):
        self.fd = fd
        self.path = path

    def release(self):
        if self.fd is None:
            return
        try:
            fcntl.flock(self.fd, fcntl.LOCK_UN)
        except Exception:
            pass
        try:
            os.close(self.fd)
        except Exception:
            pass
        self.fd = None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.release()
        return False


def acquire(path=None):
    path = path or PATH
    try:
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    except Exception:
        return None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return Lease(fd, path)


def held(path=None):
    """当前是否有别的进程持锁；probe 自己拿到就立即释放。"""
    lease = acquire(path)
    if lease is None:
        return True
    lease.release()
    return False
