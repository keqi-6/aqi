"""登录 v4：只看最后 120 字符判断当前提示，避免被历史文本误导。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, os, signal, subprocess, sys, time

LOG="/tmp/mud_session.log"; IN="/tmp/mud_in.txt"
C=json.load(open(MUD + "_creds.json"))
NAME=C["english"]; PWD=C["password"]

def tail(n=120):
    try:
        with open(LOG,encoding="utf-8",errors="ignore") as f:
            t=f.read(); return t[-n:]
    except FileNotFoundError: return ""

def send(s, wait):
    with open(IN,"a",encoding="utf-8") as f: f.write(s+"\n")
    time.sleep(wait)

def alive():
    for pid in os.listdir("/proc"):
        if not pid.isdigit(): continue
        try: argv=[a.decode(errors="ignore") for a in open(f"/proc/{pid}/cmdline","rb").read().split(b"\0") if a]
        except OSError: continue
        if any(a.endswith("mud/session.py") for a in argv): return True
    return False

if not alive():
    time.sleep(12)
    subprocess.Popen(["setsid","python3",MUD + "/session.py"],
                     stdout=open("/tmp/mud_daemon.err","w"), stderr=subprocess.STDOUT)
    time.sleep(10)

last_action = ""
for i in range(80):
    t = tail(120)
    if "这里明显的方向" in tail(600):
        print("OK in-game as", NAME); sys.exit(0)
    if "密码错误" in t:
        print("FAIL 密码错误（停止，不再重试）"); sys.exit(2)
    action = None
    if "Input 1 for GBK" in t: action = ("menu", "2", 4)
    elif "英文名字" in t: action = ("name", NAME, 5)
    elif "密码" in t: action = ("pwd", PWD, 6)
    elif "SUPPORT" in t or "请按回车" in t: action = ("enter", "ENTER", 4)
    if action and action[0] != last_action:
        send(action[1], action[2]); last_action = action[0]; continue
    if action and action[0] == last_action:
        time.sleep(3); continue
    time.sleep(2)
print("TIMEOUT:", tail(200).replace("\n"," | "))
sys.exit(3)
