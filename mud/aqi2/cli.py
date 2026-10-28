#!/usr/bin/env python3
"""DSH CLI 客户端：把一条命令发给常驻 MUD CLI 服务。"""
import json, os, socket, sys

SOCK = os.environ.get("AQI2_CLI_SOCK", "/tmp/aqi2_cli.sock")

def send(cmd, timeout=15, persist=True):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        s.connect(SOCK)
        s.sendall((json.dumps({"cmd": cmd, "timeout": timeout, "persist": bool(persist)}) + "\n").encode())
        data = b""
        while not data.endswith(b"\n"):
            chunk = s.recv(65536)
            if not chunk: break
            data += chunk
        return json.loads(data.decode("utf-8"))
    finally:
        s.close()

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
