"""一次性、可验证的登录：不重试，失败就停，避免把账号试锁。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, os, signal, subprocess, sys, time

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
CRED = json.load(open(MUD + "_creds.json"))
NAME = sys.argv[1] if len(sys.argv) > 1 else CRED.get("english", "aqi")

def tail(n=800):
    try:
        with open(LOG, encoding="utf-8", errors="ignore") as f:
            t = f.read(); return t[-n:]
    except FileNotFoundError:
        return ""

def send(s, wait):
    with open(IN, "a", encoding="utf-8") as f: f.write(s + "\n")
    time.sleep(wait)

# 1) 停掉旧会话
for pid in os.listdir("/proc"):
    if not pid.isdigit(): continue
    try: argv = [a.decode(errors="ignore") for a in open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0") if a]
    except OSError: continue
    if any(a.endswith("mud/session.py") for a in argv):
        try: os.kill(int(pid), signal.SIGTERM)
        except OSError: pass
time.sleep(15)
for f in (IN, LOG):
    try: os.remove(f)
    except FileNotFoundError: pass

# 2) 起新会话
subprocess.Popen(["setsid", "python3", MUD + "/session.py"],
                 stdout=open("/tmp/mud_daemon.err", "w"), stderr=subprocess.STDOUT)
time.sleep(10)

# 3) 按屏幕推进
for _ in range(30):
    t = tail()
    if "这里明显的方向" in t:
        print("OK 已进入游戏，账号:", NAME); sys.exit(0)
    if "Input 1 for GBK" in t:
        send("2", 4); continue
    if "英文名字" in t:
        send(NAME, 5); continue
    if "密码" in t:
        send(CRED["password"], 6)
        t2 = tail()
        if "密码错误" in t2:
            print("FAIL 密码错误，已停止（不再重试，避免锁号）"); sys.exit(2)
        continue
    if "SUPPORT" in t or "请按回车" in t:
        send("ENTER", 3); continue
    time.sleep(3)
print("TIMEOUT", tail(200).replace("\n", " | "))
sys.exit(3)
