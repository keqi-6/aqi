#!/usr/bin/env python3
"""DSH CLI 客户端：把一条命令发给常驻 MUD CLI 服务。"""
import json, os, socket, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi.core.paths import CLI_SOCK

SOCK = CLI_SOCK

def control(operation, token="", timeout=8):
    """身体控制协议；不伪装成游戏命令，不自行重试。"""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        s.connect(SOCK)
        s.sendall((json.dumps({"control": operation, "token": token}) + "\n").encode())
        data = b""
        while not data.endswith(b"\n"):
            chunk = s.recv(65536)
            if not chunk:
                break
            data += chunk
        return json.loads(data.decode("utf-8"))

def send(cmd, timeout=15, persist=False, token=None, parse=True):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        s.settimeout(float(timeout) + 3)
        s.connect(SOCK)
        s.sendall((json.dumps({"cmd": cmd, "timeout": timeout, "persist": bool(persist),
                               "token": token or "", "parse": bool(parse)}) + "\n").encode())
        data = b""
        while not data.endswith(b"\n"):
            chunk = s.recv(65536)
            if not chunk: break
            data += chunk
        return json.loads(data.decode("utf-8"))
    finally:
        s.close()


def alive(timeout=3):
    """判活：必须真的拿到房间，不以 socket 存在/无 error 为准。

    参考 PostgreSQL pg_isready：liveness 是一次真实 round-trip 的语义结果，
    不是文件存在；参考 gunicorn：用“最近一次成功证据”而非进程存在。

    瞬时 empty_raw/no_room 重试一次（0.2s）；连接拒绝/明确错误不重试。
    """
    def _probe():
        try:
            r = send("look", timeout=timeout, persist=False) or {}
        except Exception as e:
            return {"ok": False, "reason": f"{type(e).__name__}: {e}"}
        raw = str(r.get("raw") or "")
        room = (r.get("parsed") or {}).get("room") or ""
        if r.get("error") == "body_disconnected":
            return {"ok": False, "reason": "body_disconnected"}
        if r.get("error"):
            return {"ok": False, "reason": "error: " + str(r.get("error"))[:120]}
        if not raw.strip():
            return {"ok": False, "reason": "empty_raw"}
        if not room:
            return {"ok": False, "reason": "no_room"}
        return {"ok": True, "reason": "", "room": room, "raw_len": len(raw)}

    out = _probe()
    if not out.get("ok") and out.get("reason") in ("empty_raw", "no_room", "body_disconnected"):
        # 事件驱动：send() 已经等到 prompt；这里立即重试一次，不再 sleep 轮询。
        # body_disconnected 的第二次 probe 会触发 MudCLI 下一次请求重连（只读 look，不重放写）。
        out = _probe()
    return out

def main():
    if len(sys.argv) < 2:
        print("用法: aqi2/cli.py <命令> [timeout]")
        sys.exit(2)
    cmd = " ".join(sys.argv[1:-1]) if len(sys.argv) > 2 else sys.argv[1]
    timeout = float(sys.argv[-1]) if len(sys.argv) > 2 and sys.argv[-1].replace(".","",1).isdigit() else 15
    try:
        r = send(cmd, timeout)
    except Exception as e:
        print(json.dumps({"error": f"CLI 服务不可用: {type(e).__name__}: {e}"}, ensure_ascii=False))
        sys.exit(1)
    print(json.dumps(r, ensure_ascii=False, indent=1))

if __name__ == "__main__": main()
