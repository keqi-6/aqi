"""MUD TCP 传输：连接、登录、提示符 framing。不依赖旧 aqi 包。"""
from __future__ import annotations

import codecs
import json
import os
import re
import select
import socket
import time

HOST, PORT = "mud.pkuxkx.net", 8080
LOG = os.environ.get("AQI_V2_LOG", "/tmp/aqi_v2_session.log")
PROMPT = re.compile(r"(?m)^>\s*$")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]|\x1b\][^\x07]*\x07")
ROOM = re.compile(r"^\s*[^\s].{0,18}?\s+-\s*(?:[★☆✦✧·]\s*)?$", re.M)


class BodyDisconnected(RuntimeError):
    pass


class BodyUnknown(RuntimeError):
    """命令可能已到达服务器，但没有读到提示符；不得自动重放。"""


class Mud:
    def __init__(self, host=HOST, port=PORT):
        self.host, self.port = host, port
        self.sock = None
        self.buf = ""
        self.logged_in = False
        self.last_error = ""
        self._decoder = codecs.getincrementaldecoder("gbk")("replace")

    def close(self):
        try:
            if self.sock:
                self.sock.close()
        except OSError:
            pass
        self.sock = None
        self.logged_in = False
        self.buf = ""

    def connect(self):
        self.close()
        self.sock = socket.create_connection((self.host, self.port), timeout=15)
        self.sock.setblocking(False)
        self.buf = ""
        self.last_error = ""
        self.login()

    def _recv(self, seconds=0.2):
        if not self.sock:
            raise BodyDisconnected("not connected")
        r, _, _ = select.select([self.sock], [], [], seconds)
        if not r:
            return ""
        try:
            data = self.sock.recv(8192)
        except OSError as e:
            self.close()
            raise BodyDisconnected(str(e))
        if not data:
            self.close()
            raise BodyDisconnected("peer closed")
        text = self._decoder.decode(data)
        text = ANSI.sub("", text)
        text = re.sub(r"[\x00-\x08\x0b-\x1f]", "", text)
        self.buf += text
        return text

    def read_until(self, pred, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            self._recv(0.2)
            if pred(self.buf):
                return self.buf
            if not self.sock:
                break
        return self.buf

    def read_prompt(self, timeout=15):
        return self.read_until(lambda b: bool(PROMPT.search(b)), timeout)

    def _send_raw(self, line):
        if not self.sock:
            self.connect()
        self.buf = ""
        try:
            self.sock.sendall((line + "\n").encode("utf-8"))
        except OSError as e:
            self.close()
            raise BodyDisconnected(str(e))

    def _load_creds(self):
        for p in ("/opt/qqbot/mud_creds.json", "/opt/qqbot/mud/_creds.json"):
            try:
                return json.load(open(p, encoding="utf-8"))
            except Exception:
                continue
        raise RuntimeError("没有 MUD 凭据")

    def login(self):
        self._decoder = codecs.getincrementaldecoder("gbk")("replace")
        self.read_until(lambda b: "GBK" in b or "UTF8" in b or "英文名字" in b, 12)
        if "GBK" in self.buf or "UTF8" in self.buf:
            self._send_raw("2")
            self._decoder = codecs.getincrementaldecoder("utf-8")("replace")
            self.read_until(lambda b: "英文名字" in b or "密码" in b, 12)
        creds = self._load_creds()
        if "英文名字" in self.buf:
            self._send_raw(str(creds.get("english") or ""))
            self.read_until(lambda b: "密码" in b, 10)
        if "密码" in self.buf:
            self._send_raw(str(creds.get("password") or ""))
            self.read_until(lambda b: PROMPT.search(b) or "SUPPORT" in b or "赶出去" in b, 20)
        for _ in range(2):
            if "SUPPORT" in self.buf or "支持MXP" in self.buf:
                self._send_raw("")
                self.read_until(lambda b: PROMPT.search(b), 10)
            if "赶出去" in self.buf or "(y/n)" in self.buf:
                self._send_raw("y")
                self.read_until(lambda b: PROMPT.search(b), 10)
        self._send_raw("look")
        self.read_prompt(10)
        if not ROOM.search(self.buf):
            self.close()
            raise BodyDisconnected("登录后没有读到房间")
        self.logged_in = True

    def send(self, cmd, timeout=20):
        if not self.sock or not self.logged_in:
            self.connect()
        self._send_raw(str(cmd))
        raw = self.read_prompt(timeout)
        if not PROMPT.search(raw):
            self.close()
            raise BodyUnknown(f"no prompt after {cmd!r}")
        try:
            with open(LOG, "a", encoding="utf-8") as f:
                f.write("\n>>> " + str(cmd) + "\n" + raw)
        except OSError:
            pass
        return raw
