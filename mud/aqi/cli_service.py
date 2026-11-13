"""常驻 CLI 服务：DSH/本地通过 Unix socket 直接发 MUD 命令。"""
import argparse, fcntl, json, os, select, socket, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi.transport.mud import MudCLI, BodyDisconnected
from aqi.observe import parse
from aqi import catalog
from aqi.core import driver, presence
from aqi.memory import facade
from aqi.core.paths import CLI_SOCK, CLI_LOCK, INSTANCE

SOCK = CLI_SOCK
LOCK = CLI_LOCK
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
    """P1：服务只做传输；world 只由 brain/reducer 写，任何客户端都不再持久化。

    保留函数签名，避免旧调用方 import 失败；返回值恒为 False。
    """
    return False


_WAKE_PAT = ("告诉你", "攻击你", "打中", "向你发难", "对你喝道", "对你说道")


def _should_wake(raw):
    """传输层事件：有人对她说话/动手 → 请求提前醒一轮（只认格式，不判语义）。"""
    t = str(raw or "")
    return any(p in t for p in _WAKE_PAT)


def _receive_idle(cli):
    """只有宿主在命令之间调用；来源提交后才通知，失败先断开身体。"""
    if INSTANCE:
        try:
            running = (presence.lifecycle_read()["state"] == "running"
                       and bool(getattr(cli, "_run_token", None)))
        except Exception:
            cli._run_token = None
            cli.close()
            raise
        if not running:
            cli._run_token = None
            cli.close()
            return
    try:
        raw = cli.receive_idle()
    except BodyDisconnected:
        return
    if not cli.connected:
        cli._idle_wake_tail = ""
    if not raw:
        return
    try:
        facade.remember_transport_receipt({"raw": raw})
    except Exception:
        cli._run_token = None
        cli.close()
        if INSTANCE:
            presence.lifecycle_write("failed", "storage_fault")
        raise
    # 只拼接有界格式尾巴以识别跨接收边界的旧唤醒格式；不解析含义。
    tail = getattr(cli, "_idle_wake_tail", "")
    wake_text = tail + raw
    new_match = any(p in wake_text[max(0, len(tail) - len(p) + 1):] for p in _WAKE_PAT)
    cli._idle_wake_tail = wake_text[-(max(map(len, _WAKE_PAT)) - 1):]
    try:
        if new_match:
            import wake
            wake.request("mud")
    except Exception:
        pass


def _wait_request(srv, cli):
    """等本地请求或现有游戏socket就绪；每次最多收一块，避免请求饥饿。"""
    body_socket = cli.sock if cli.connected else None
    readers = [srv] + ([body_socket] if body_socket is not None else [])
    ready, _, _ = select.select(readers, [], [])
    if body_socket is not None and body_socket in ready:
        _receive_idle(cli)
    return srv in ready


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

def _instance_request(cli, req):
    """实例控制门禁；None 表示可在现有连接上执行普通命令。"""
    op = req.get("control")
    if op == "status":
        try:
            state = presence.lifecycle_read()
        except Exception:
            state = {"state": "failed", "reason": "storage_fault"}
        return {"lifecycle": state, "transport": cli.health()}
    token = str(req.get("token") or "")
    if not token or not driver.held() or token != driver.current_token():
        return {"error": "invalid_driver", "stop_reason": "service_fault"}
    if op == "pause":
        cli._idle_wake_tail = ""
        cli._run_token = None
        return {"error": "", "cleanup": cli.disconnect_once(), "transport": cli.health()}
    try:
        state = presence.lifecycle_read()
        if state["state"] != "running":
            raise presence.RunStopped(state.get("reason") or "paused")
        import budget
        from aqi.core.llmcfg import creds
        config = creds()
        if not config:
            raise presence.RunStopped("model_config")
        try:
            budget.preflight(config, allow_finish=(not op and state.get("phase") == "finishing"))
        except budget.BudgetError as e:
            raise presence.budget_stop(e) from e
        if op == "resume":
            cli._idle_wake_tail = ""
            cli.disconnect_once()
            cli.connect()
            cli._run_token = token
            return {"error": "", "transport": cli.health()}
        if op:
            raise presence.RunStopped("service_fault", "unknown control")
        if getattr(cli, "_run_token", None) != token:
            raise presence.RunStopped("resume_required")
        if not cli.connected or not cli.logged_in:
            raise presence.RunStopped("disconnected")
        return None
    except presence.RunStopped as e:
        reason, detail = e.reason, e.detail
    except Exception as e:
        reason = "service_fault" if op == "resume" else "storage_fault"
        detail = type(e).__name__
    cli._run_token = None
    cli.close()
    return {"error": reason, "detail": detail, "stop_reason": reason,
            "transport": cli.health(), "action": {"known": False, "ok": False}}


def serve(sock_path=SOCK):
    if INSTANCE and sock_path != SOCK:
        raise ValueError("新实例 socket 请通过 AQI_CLI_SOCK 配置，客户端与服务必须一致")
    if len(os.fsencode(sock_path)) > 103:
        raise ValueError("Unix socket 路径过长")
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    os.makedirs(os.path.dirname(sock_path), exist_ok=True)
    lock = acquire_lock()
    if lock is None:
        print(f"cli_service already running (lock busy: {LOCK})", file=sys.stderr)
        return 2
    cli = None
    srv = None
    try:
        cli = MudCLI()
        try:
            if not INSTANCE:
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
            if not _wait_request(srv, cli):
                continue
            conn, _ = srv.accept()
            try:
                data = b""
                while not data.endswith(b"\n"):
                    chunk = conn.recv(65536)
                    if not chunk: break
                    data += chunk
                req = json.loads(data.decode("utf-8"))
                cmd = str(req.get("cmd") or "")
                if INSTANCE:
                    resp = _instance_request(cli, req)
                    if resp is not None:
                        conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode())
                        continue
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
                do_parse = _parse_requested(req)
                try:
                    # 状态/拒绝请求不切断空闲来话；实际命令才建立新的回显边界。
                    cli._idle_wake_tail = ""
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
                # P1：服务只做传输；world 只由 brain/reducer 写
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
