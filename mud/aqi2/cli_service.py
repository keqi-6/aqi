"""常驻 CLI 服务：DSH/本地通过 Unix socket 直接发 MUD 命令。"""
import argparse, json, os, socket, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi2.transport import MudCLI
from aqi2.observe import parse
from aqi2 import persist, learn
from aqi2.result import judge
from aqi.core import driver

SOCK = "/tmp/aqi2_cli.sock"


def _persist_requested(req):
    return (req or {}).get("persist", True) is not False


def _driver_busy(req):
    return _persist_requested(req) and driver.held()

def serve(sock_path=SOCK):
    cli = MudCLI()
    cli.connect()
    try: os.unlink(sock_path)
    except FileNotFoundError: pass
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(sock_path); os.chmod(sock_path, 0o600); srv.listen(8)
    try:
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
                if _driver_busy(req):
                    resp = {"error": "driver_busy", "driver": True,
                            "cmd": cmd, "persisted": False}
                    conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode())
                    continue
                do_persist = _persist_requested(req)
                before = persist.current()
                raw = cli.send(cmd, timeout=float(req.get("timeout") or 15))
                obs = parse(cmd, raw)
                resp = {"cmd": cmd, "raw": raw, "parsed": obs.parsed, "error": obs.error}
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
        cli.close(); srv.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sock", default=SOCK)
    args = ap.parse_args()
    serve(args.sock)

if __name__ == "__main__":
    main()
