"""进程识别：只认精确 argv，不用命令行子串。

`pgrep -f 'cli_service.py'` 会把 `bash -c '... cli_service.py ...'` 当成身体，
导致 health 误报双身体、watchdog 误判 already running。
"""
import os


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
        if argv[1].rstrip("/").endswith("/aqi2/cli_service.py"):
            out.append(int(p))
    return out
