"""单驱动者租约：同一时刻只允许一个进程写 world / 驱动 MUD。

只做本地 advisory lock，不涉及业务；cli_brain 持锁。cli_service 只做传输、
不再持久化；写命令仍要求租约 token。spontaneous 只写独立的 proactive 运行态。

"""
import fcntl
import os
import uuid
from aqi.core.paths import resource

PATH = resource("AQI_DRIVER_LOCK", "aqi_driver.lock", "/tmp/aqi_driver.lock")
TOKEN_PATH = resource("AQI_DRIVER_TOKEN_FILE", "aqi_driver.token", "/tmp/aqi_driver.token")


class Lease:
    def __init__(self, fd, path, token=""):
        self.fd = fd
        self.path = path
        self.token = token

    def release(self):
        if self.fd is None:
            return
        try:
            # 只删除自己的 token，避免误删下一个租约的
            try:
                if current_token() == self.token:
                    os.unlink(TOKEN_PATH)
            except OSError:
                pass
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
        os.makedirs(os.path.dirname(path), exist_ok=True)
        os.makedirs(os.path.dirname(TOKEN_PATH), exist_ok=True)
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    except Exception:
        return None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    token = uuid.uuid4().hex
    try:
        with open(TOKEN_PATH, "w", encoding="utf-8") as f:
            f.write(token)
        os.chmod(TOKEN_PATH, 0o600)
    except Exception:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
        return None
    return Lease(fd, path, token)


def current_token(path=None):
    """当前租约 token；没有租约时返回空串。"""
    try:
        return open(TOKEN_PATH, encoding="utf-8").read().strip()
    except Exception:
        return ""


def held(path=None):
    """当前是否有别的进程持锁；probe 自己拿到就立即释放。"""
    lease = acquire(path)
    if lease is None:
        return True
    lease.release()
    return False
