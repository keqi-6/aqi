"""常驻 CLI 服务：DSH/本地通过 Unix socket 直接发 MUD 命令。"""
import argparse, fcntl, json, os, socket, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi2.transport import MudCLI, BodyDisconnected
from aqi2.observe import parse
from aqi2 import persist, learn
from aqi2.result import judge
from aqi2 import catalog
from aqi.core import driver

SOCK = "/tmp/aqi2_cli.sock"
LOCK = "/tmp/aqi2_cli.lock"
HP_MIN_INTERVAL = 2.0


def hp_guard(cmd, last_hp_at, now):
    """单身体层做全局 hp 节流：多个客户端共用同一 TCP 身体。

    服务端 hp.c:221 的规则是按玩家计时，不按客户端进程；所以必须由
    唯一持有连接的 cli_service 统一守 2 秒，而不是每个 Body 各守一份。
    """
    head = str(cmd or "").strip().split()[0].lower() if str(cmd or "").strip() else ""
    if head == "hp":
        if last_hp_at and now - last_hp_at < HP_MIN_INTERVAL:
            return False, last_hp_at
        return True, now
    return True, last_hp_at


def acquire_lock(path=LOCK):
    """进程生命周期锁：拿不到就说明已有身体，返回 None。

    flock 由内核在进程退出时释放，比 pidfile 更抗 PID 复用/stale。
    """
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return fd


def release_lock(fd):
    if fd is None:
        return
    try:
        fcntl.flock(fd, fcntl.LOCK_UN)
    except OSError:
        pass
    try:
        os.close(fd)
    except OSError:
        pass


def _persist_requested(req):
    return (req or {}).get("persist", True) is not False


def _parse_requested(req):
    return (req or {}).get("parse", True) is not False


def _effective_persist(req):
    # 跳过解析就没有 Observation 可持久化；不能写半个 world
    return _persist_requested(req) and _parse_requested(req)


_WAKE_PAT = ("告诉你", "攻击你", "打中", "向你发难", "对你喝道", "对你说道")


def _should_wake(raw):
    """传输层事件：有人对她说话/动手 → 请求提前醒一轮（只认格式，不判语义）。"""
    t = str(raw or "")
    return any(p in t for p in _WAKE_PAT)


def _disconnect_response(cli, cmd, err):
    """断线是显式状态，不是空 raw；写命令结果未知，不重放。"""
    return {"error": "body_disconnected", "detail": str(err)[:200],
            "transport": cli.health(), "cmd": cmd, "persisted": False,
            "action": {"ok": False, "known": False,
                       "error": "body_disconnected", "changes": {}}}


def _driver_reject(req):
    """单驱动 + token：写命令必须由当前 lease 持有者发；读命令放行。

    只靠 `driver.held()` 不够：启动窗口里还没人持锁，任何客户端都能写。
    所以写命令必须有当前 token；没有租约直接 no_driver_lease。
    """
    cmd = (req or {}).get("cmd") or ""
    if catalog.is_readonly(cmd):
        return ""
    if not driver.held():
        return "no_driver_lease"
    tok = str((req or {}).get("token") or "")
    cur = driver.current_token()
    if tok and cur and tok == cur:
        return ""
    return "driver_busy"


def _driver_busy(req):
    return bool(_driver_reject(req))

def serve(sock_path=SOCK):
    lock = acquire_lock()
    if lock is None:
        print(f"cli_service already running (lock busy: {LOCK})", file=sys.stderr)
        return 2
    cli = None
    srv = None
    try:
        cli = MudCLI()
        try:
            cli.connect()
        except Exception as ce:
            # 启动时身体不可用也要把服务拉起来：下一次请求会再试重连；
            # 不再因为一次登录失败就让整个 Unix socket 消失。
            print(f"initial body connect failed: {type(ce).__name__}: {ce}",
                  file=sys.stderr, flush=True)
        try: os.unlink(sock_path)
        except FileNotFoundError: pass
        srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        srv.bind(sock_path); os.chmod(sock_path, 0o600); srv.listen(8)
        last_hp_at = 0.0
        while True:
            conn, _ = srv.accept()
            try:
                data = b""
                while not data.endswith(b"\n"):
                    chunk = conn.recv(65536)
                    if not chunk: break
                    data += chunk
                req = json.loads(data.decode("utf-8"))
                cmd = str(req.get("cmd") or "")
                _reject = _driver_reject(req)
                if _reject:
                    resp = {"error": _reject, "driver": True,
                            "cmd": cmd, "persisted": False}
                    conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode())
                    continue
                ok_hp, last_hp_at = hp_guard(cmd, last_hp_at, time.time())
                if not ok_hp:
                    resp = {"cmd": cmd, "raw": "你用HP太频繁了，请尽量使用hpbrief命令，节约系统资源，谢谢。\n> ",
                            "parsed": {}, "error": "", "persisted": False, "throttled": True}
                    conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode())
                    continue
                do_persist = _effective_persist(req)
                do_parse = _parse_requested(req)
                before = persist.current()
                try:
                    raw = cli.send(cmd, timeout=float(req.get("timeout") or 15))
                except BodyDisconnected as be:
                    resp = _disconnect_response(cli, cmd, be)
                    print(f"body_disconnected cmd={cmd!r}: {be}", file=sys.stderr, flush=True)
                    conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode())
                    continue
                try:
                    if _should_wake(raw):
                        import wake as _wk
                        _wk.request("mud")
                except Exception:
                    pass
                if do_parse:
                    obs = parse(cmd, raw)
                    resp = {"cmd": cmd, "raw": raw, "parsed": obs.parsed, "error": obs.error}
                else:
                    obs = None
                    resp = {"cmd": cmd, "raw": raw, "parsed": {}, "error": "",
                            "parse_skipped": True}
                if do_persist:
                    try:
                        persist.record(obs, merge_map=True)
                        resp["persisted"] = True
                    except Exception as pe:
                        # 命令本身仍返回；持久化失败必须显式暴露，不静默吞掉
                        resp["persisted"] = False
                        resp["persist_error"] = f"{type(pe).__name__}: {pe}"
                    after = persist.current() or before
                    res = judge(cmd, before, after, raw)
                    resp["action"] = {"ok": res.ok, "known": res.known,
                                      "error": res.error, "changes": res.changes}
                    try:
                        resp["learned"] = bool(learn.record_action(res, raw))
                        if str(cmd).strip().lower() == "help" or str(cmd).strip().lower().startswith("help "):
                            resp["help_learned"] = bool(learn.record_help(cmd, raw))
                    except Exception as le:
                        resp["learned"] = False
                        resp["learn_error"] = f"{type(le).__name__}: {le}"
                else:
                    # 驱动方（brain/turn）自己写 world 并学习；服务只做传输
                    resp["persisted"] = False
                    resp["persist_skipped"] = True
                    resp["action"] = {"ok": False, "known": False, "error": "", "changes": {}}
                    resp["learned"] = False
                conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode())
            except Exception as e:
                try: conn.sendall((json.dumps({"error": f"{type(e).__name__}: {e}"}) + "\n").encode())
                except Exception: pass
            finally:
                conn.close()
    finally:
        if cli is not None:
            try: cli.close()
            except Exception: pass
        if srv is not None:
            try: srv.close()
            except Exception: pass
        release_lock(lock)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sock", default=SOCK)
    args = ap.parse_args()
    return serve(args.sock)

if __name__ == "__main__":
    raise SystemExit(main())
