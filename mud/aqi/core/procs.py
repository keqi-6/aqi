"""进程识别：只认精确 argv，不用命令行子串。

`pgrep -f 'cli_service.py'` 会把 `bash -c '... cli_service.py ...'` 当成身体，
导致 health 误报双身体、watchdog 误判 already running。
"""
import os
from aqi.core.paths import INSTANCE


def same_instance(pid):
    """旧实例只匹配无 AQI_INSTANCE 的进程，新实例只匹配自己的根目录。"""
    try:
        with open(f"/proc/{pid}/environ", "rb") as f:
            entries = f.read().split(b"\0")
        env = dict(x.split(b"=", 1) for x in entries if b"=" in x)
        root = os.fsdecode(env.get(b"AQI_INSTANCE", b""))
        return (os.path.realpath(root) if root else "") == INSTANCE
    except OSError:
        return False


def _argv(pid):
    try:
        b = open("/proc/%s/cmdline" % pid, "rb").read()
        return [x.decode("utf-8", "replace") for x in b.split(b"\0") if x]
    except OSError:
        return []


def cli_pids():
    out = []
    me = os.getpid()
    for p in os.listdir("/proc"):
        if not p.isdigit() or int(p) == me:
            continue
        argv = _argv(p)
        if len(argv) < 2:
            continue
        if not argv[0].endswith("python3"):
            continue
        if argv[1].rstrip("/").endswith("/aqi2/cli_service.py") and same_instance(p):
            out.append(int(p))
    return out
