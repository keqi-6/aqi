"""常驻 CLI 服务：DSH/本地通过 Unix socket 直接发 MUD 命令。"""
import argparse, json, os, socket, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi2.transport import MudCLI
from aqi2.observe import parse

SOCK = "/tmp/aqi2_cli.sock"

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
                raw = cli.send(cmd, timeout=float(req.get("timeout") or 15))
                obs = parse(cmd, raw)
                resp = {"cmd": cmd, "raw": raw, "parsed": obs.parsed, "error": obs.error}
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
