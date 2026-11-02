#!/usr/bin/env python3
"""v2 MUD 常驻身体：单 TCP 登录，Unix socket 请求/响应。"""
from __future__ import annotations

import fcntl
import json
import os
import socket
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse
from transport import BodyDisconnected, BodyUnknown, Mud

SOCK = os.environ.get("AQI_V2_SOCK", "/tmp/aqi_v2.sock")
LOCK = os.environ.get("AQI_V2_LOCK", "/tmp/aqi_v2.lock")


def parse_cmd(cmd, raw):
    c = str(cmd or "").strip().lower()
    if c.startswith("look"):
        return parse.look(raw).fields
    if c.startswith("hp"):
        return parse.hp(raw).fields
    if c in ("i", "inventory"):
        return parse.inventory(raw).fields
    return {}


def handle(mud, req):
    op = req.get("op")
    if op == "status":
        raw = mud.send("look", timeout=float(req.get("timeout") or 10))
        return {"ok": True, "room": parse.look(raw).fields.get("room"), "raw_len": len(raw)}
    if op == "perceive":
        look = mud.send("look", timeout=float(req.get("timeout") or 15))
        hp = mud.send("hp", timeout=float(req.get("timeout") or 15))
        inv = mud.send("i", timeout=float(req.get("timeout") or 15))
        return {"ok": True, "look": parse.look(look).fields,
                "hp": parse.hp(hp).fields, "inventory": parse.inventory(inv).fields,
                "raw_len": {"look": len(look), "hp": len(hp), "i": len(inv)}}
    if op == "act":
        cmd = str(req.get("cmd") or "")
        raw = mud.send(cmd, timeout=float(req.get("timeout") or 20))
        parsed = parse_cmd(cmd, raw)
        known = bool(parsed)
        warning = ""
        if "用HP太频繁" in raw or "用hp太频繁" in raw:
            known = False
            warning = "rate_limited"
        elif cmd.strip().lower().split()[:1] in (["look"], ["hp"], ["i"], ["inventory"]) and not parsed:
            known = False
            warning = "no_structured_result"
        return {"ok": True, "known": known, "warning": warning, "cmd": cmd,
                "parsed": parsed, "raw_tail": raw[-600:], "raw_len": len(raw)}
    return {"ok": False, "error": "unknown_op"}


def serve():
    pid_path = "/tmp/aqi_v2.pid"
    try:
        open(pid_path, "w").write(str(os.getpid()))
    except OSError:
        pass
    fd = os.open(LOCK, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("v2 body already running", file=sys.stderr)
        return 2
    mud = Mud()
    try:
        mud.connect()
    except Exception as e:
        print(f"initial connect failed: {type(e).__name__}: {e}", file=sys.stderr)
    try:
        os.unlink(SOCK)
    except FileNotFoundError:
        pass
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(SOCK)
    os.chmod(SOCK, 0o600)
    srv.listen(8)
    print(f"v2 body listening {SOCK}", file=sys.stderr, flush=True)
    try:
        while True:
            conn, _ = srv.accept()
            try:
                data = b""
                while not data.endswith(b"\n"):
                    chunk = conn.recv(65536)
                    if not chunk:
                        break
                    data += chunk
                req = json.loads(data.decode("utf-8") or "{}")
                try:
                    resp = handle(mud, req)
                except BodyDisconnected as e:
                    resp = {"ok": False, "error": "body_disconnected", "detail": str(e)}
                except BodyUnknown as e:
                    resp = {"ok": False, "error": "unknown", "detail": str(e)}
                conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode())
            except Exception as e:
                try:
                    conn.sendall((json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}"}) + "\n").encode())
                except OSError:
                    pass
            finally:
                conn.close()
    finally:
        srv.close()
        mud.close()
        try:
            os.unlink(SOCK)
        except OSError:
            pass
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
        try:
            os.unlink(pid_path)
        except OSError:
            pass


if __name__ == "__main__":
    raise SystemExit(serve())
