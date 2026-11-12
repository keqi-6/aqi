"""进程管理：按 /proc 精确匹配，不靠 pkill -f（它会把调用者自己也算进去）。
用法：python3 svc.py status|stop|start <名字>
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
_os.environ.setdefault("TZ", "Asia/Shanghai")
try:
    import time as _time0
    _time0.tzset()
except Exception:
    pass
from aqi.core.paths import ROOT, MUD, INSTANCE, rt
import os, signal, subprocess, sys, time

SERVICES = {
    "keepalive": ["bash", MUD + "/keepalive.sh"],
    "spont":     ["bash", MUD + "/spont.sh"],
    "daemon":    ["bash", MUD + "/daemon.sh"],
    "emb":       [ROOT + "/emb/bin/python", "-m", "uvicorn", "mud.emb_server:app",
                  "--host", "127.0.0.1", "--port", "8765"],
    "panel":     ["python3", ROOT + "/scripts/panel.py"],
    "pilot":     ["bash", MUD + "/pilot_loop.sh"],
    "inner":     ["python3", MUD + "/inner_tick.py"],
    "cli":       ["python3", MUD + "/aqi2/cli_service.py"],
    "watchdog":  ["bash", ROOT + "/scripts/watchdog.sh"],
}

def procs():
    out = {}
    me = os.getpid()
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == me: continue
        try:
            argv = [a.decode(errors="ignore") for a in open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0") if a]
        except OSError:
            continue
        if argv: out[int(pid)] = argv
    return out

def find(name):
    if name == "cli":
        try:
            from aqi.core import procs as _procmod
            return _procmod.cli_pids()
        except Exception:
            return []
    target = " ".join(SERVICES.get(name, [name]))
    key = target.split("/")[-1]
    hits = []
    for pid, argv in procs().items():
        from aqi.core.procs import same_instance
        if not same_instance(pid):
            continue
        line = " ".join(argv)
        if "svc.py" in line: continue
        if target in line or (key and key in line and name in line):
            hits.append(pid)
    return hits

def status(name=None):
    names = [name] if name else list(SERVICES)
    for n in names:
        ps = find(n)
        print(f"{n:10s} {'运行 ' + str(ps) if ps else '未运行'}")

def stop(name):
    for pid in find(name):
        try: os.kill(pid, signal.SIGTERM)
        except OSError: pass
    time.sleep(1)


def _wait_gone(name, timeout=10):
    """SIGTERM 后确认进程真的退出；不退就按精确 PID SIGKILL，避免双身体。"""
    end = time.time() + timeout
    while time.time() < end:
        if not find(name):
            return True
        time.sleep(0.2)
    for pid in find(name):
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    time.sleep(0.5)
    return not find(name)

def health():
    if INSTANCE:
        raise RuntimeError("旧 health 包含 QQ 与全局状态；新实例请检查独立 CLI 与运行目录")
    import json, os, time, urllib.request
    now = time.time()
    print("== services ==")
    status()
    print("== dependencies ==")
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/health", timeout=3) as r:
            print("emb        ok", r.status)
    except Exception as e:
        print("emb        FAIL", type(e).__name__)
    for name, path in (("selfstate", MUD + "/selfstate.json"), ("world", MUD + "/world.json")):
        try:
            age = now - os.path.getmtime(path)
            d = json.load(open(path, encoding="utf-8"))
            print(f"{name:10s} age={age:.0f}s keys={len(d)}")
        except Exception as e:
            print(f"{name:10s} FAIL {type(e).__name__}")
    try:
        st = os.path.getmtime("/tmp/mud_session.log")
        print(f"mud_log    age={now-st:.0f}s")
    except Exception:
        print("mud_log    missing")

def log_path(name):
    """每个服务的子进程输出落盘：崩溃时留下 traceback，不再 DEVNULL。"""
    return rt(f"aqi_svc_{name}.log") if INSTANCE else f"/tmp/aqi_svc_{name}.log"


def start_marker(name):
    return f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] start {name}\n"


def start_age(path, now=None):
    """日志里最后一次启动距今多少秒；没有启动行返回 None。"""
    import re
    try:
        lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()[-200:]
    except Exception:
        return None
    for line in reversed(lines):
        m = re.match(r"^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\] start ", line.strip())
        if not m:
            continue
        try:
            ts = time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
            return max(0.0, (time.time() if now is None else float(now)) - ts)
        except Exception:
            return None
    return None


def last_error(path, n=400):
    """日志里最后一条异常/断线原因；没有就空。"""
    import re
    try:
        lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()[-int(n):]
    except Exception:
        return ""
    for line in reversed(lines):
        s = line.strip()
        if re.match(r"^[A-Za-z_.]*(Error|Exception):", s):
            return s[:200]
    for line in reversed(lines):
        s = line.strip()
        if not s or s.startswith("["):
            continue
        low = s.lower()
        if any(k in low for k in ("error", "traceback", "disconnected", "refused", "exception")):
            return s[:200]
    return ""


def cli_state(pids, alive, start_age_s):
    """CLI 决策纯函数：0→start；1 且身体死→restart；启动中/活着→不动；>1→人工。"""
    n = len(pids or [])
    if n == 0:
        return "start"
    if n > 1:
        return "manual"
    if start_age_s is not None and start_age_s <= 120:
        return "starting"
    return "running" if alive else "restart"


def start(name):
    if INSTANCE and name != "cli":
        raise RuntimeError("新实例暂只支持独立 CLI 身体；旧常驻/QQ 服务未迁移，拒绝启动")
    if name == "cli":
        hits = find("cli")
        alive = False
        if hits:
            try:
                from aqi2 import cli as _cli
                alive = bool(_cli.alive(timeout=3).get("ok"))
            except Exception:
                alive = False
        act = cli_state(hits, alive, start_age(log_path("cli")))
        if act == "running":
            print("already running:", name, hits)
            return
        if act == "starting":
            print("already starting:", name, hits)
            return
        if act == "manual":
            print("multiple cli bodies, refuse to auto-start:", hits)
            return
        if act == "restart":
            print("cli body unavailable, restarting:", hits)
            stop(name)
            if not _wait_gone(name):
                print("stop failed; refuse to start a second body")
                return
    else:
        # 非 cli 服务：已存在就 no-op，避免 watchdog/boot 重复拉起 inner 等
        # 单例服务。cli 有自己的 alive/restart 判定，不走这里。
        hits = find(name)
        if hits:
            print("already running:", name, hits)
            return
    cmd = SERVICES[name]
    lp = log_path(name)
    with open(lp, "a", encoding="utf-8") as f:
        f.write(start_marker(name)); f.flush()
    out = open(lp, "a", encoding="utf-8")
    subprocess.Popen(cmd, start_new_session=True,
                     stdout=out, stderr=out,
                     cwd=ROOT + "")
    out.close()
    time.sleep(2)
    print("started:", name, find(name), "log:", lp)

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "status"
    name = sys.argv[2] if len(sys.argv) > 2 else None
    if action in ("stop", "start", "restart") and not name:
        print("用法: python3 svc.py {status|stop|start|restart} <名字>"); sys.exit(2)
    if action == "status": status(name)
    elif action == "health": health()
    elif action == "stop": stop(name)
    elif action == "start": start(name)
    elif action == "restart": stop(name); _wait_gone(name); start(name)
