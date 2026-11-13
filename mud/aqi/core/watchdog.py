"""运维 watchdog 决策：只在“真的坏了且没人驱动”时做有界恢复。

- 连续 2 次 CLI 不可用；
- 没有 cli_brain 在跑（避免把命令灌进登录流程）；
- 冷却 900s，每小时最多 3 次；
- 0 个进程 → start；1 个 → restart；>1 → 不动（人工）。
"""
import json, os, subprocess, sys, time

STATE = "/tmp/aqi_watchdog.json"
LOCK = "/tmp/aqi_watchdog.lock"
COOLDOWN = 900
MAX_PER_HOUR = 3


def decide(now, fails, last_restart_ts, restarts, brain_running, pids):
    if brain_running or fails < 2:
        return ""
    recent = [t for t in (restarts or []) if 0 <= now - float(t) < 3600]
    if len(recent) >= MAX_PER_HOUR:
        return ""
    n = len(pids or [])
    if n == 0:
        # 没有身体可杀，start 不受冷却限制；失败每轮重试，仍受每小时上限
        return "start"
    if n == 1:
        if last_restart_ts and now - float(last_restart_ts) < COOLDOWN:
            return ""
        return "restart"
    return ""


def _mud_path():
    """scripts/watchdog.sh 以脚本方式运行时 sys.path[0] 是 aqi/core；这里显式回到 mud。"""
    p = os.environ.get("AQI_MUD")
    if p:
        return os.path.abspath(p)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _pids():
    try:
        p = _mud_path()
        if p not in sys.path:
            sys.path.insert(0, p)
        from aqi.core import procs
        return procs.cli_pids()
    except Exception:
        return []


def _brain_running():
    try:
        return subprocess.run(["pgrep", "-f", "aqi/cli_brain[.]py"],
                              capture_output=True, text=True, timeout=5).returncode == 0
    except Exception:
        return True  # 不确定时不动


def main():
    # 本文件会被 watchdog.sh 以脚本方式直跑（sys.path[0] = mud/aqi/core），
    # 所以 aqi.* 必须在补齐 mud/ 之后才导入——复用 _pids() 已有的同一套办法。
    p = _mud_path()
    if p not in sys.path:
        sys.path.insert(0, p)
    from aqi.core.paths import INSTANCE, ROOT, MUD
    if INSTANCE:
        raise RuntimeError("新实例不使用旧全局 watchdog")
    try:
        st = json.load(open(os.path.join(ROOT, "status.json"), encoding="utf-8"))
    except Exception:
        return 0
    if time.time() - float(st.get("time_epoch") or 0) > 600:
        # 兼容老 status：用文件 mtime
        try:
            if time.time() - os.path.getmtime(os.path.join(ROOT, "status.json")) > 600:
                return 0
        except Exception:
            return 0
    checks = st.get("checks") or {}
    if checks.get("CLI身体") or st.get("cli_starting"):
        state = {"fails": 0, "last": 0, "restarts": []}
        try:
            old = json.load(open(STATE, encoding="utf-8"))
            state["last"] = old.get("last", 0)
            state["restarts"] = old.get("restarts", [])
        except Exception:
            pass
        json.dump(state, open(STATE, "w"))
        return 0
    try:
        state = json.load(open(STATE, encoding="utf-8"))
    except Exception:
        state = {}
    now = time.time()
    fails = int(state.get("fails", 0)) + 1
    last = float(state.get("last", 0) or 0)
    restarts = [float(x) for x in (state.get("restarts") or [])]
    pids = _pids()
    brain = _brain_running()
    action = decide(now, fails, last, restarts, brain, pids)
    if action:
        cmd = [sys.executable, os.path.join(MUD, "svc.py"), action, "cli"]
        try:
            subprocess.run(cmd, timeout=60)
        except Exception as e:
            with open("/tmp/watchdog.log", "a") as f:
                f.write(f"[{time.strftime('%H:%M:%S')}] CLI {action} exec failed: "
                        f"{type(e).__name__}: {e}\n")
        time.sleep(2)
        after = _pids()
        if after:
            restarts.append(now)
            last = now
            fails = 0
            with open("/tmp/watchdog.log", "a") as f:
                f.write(f"[{time.strftime('%H:%M:%S')}] CLI {action} ok pids={after} brain={brain}\n")
        else:
            with open("/tmp/watchdog.log", "a") as f:
                f.write(f"[{time.strftime('%H:%M:%S')}] CLI {action} failed (no pid) brain={brain}\n")
    json.dump({"fails": fails, "last": last, "restarts": restarts[-12:]},
              open(STATE, "w"))
    return 0


if __name__ == "__main__":
    import fcntl
    fd = os.open(LOCK, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(0)
    try:
        sys.exit(main())
    finally:
        os.close(fd)
