"""状态机登录：只按当前提示动作，每个提示只回应一次；密码错就停。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, os, signal, subprocess, sys, time

LOG="/tmp/mud_session.log"; IN="/tmp/mud_in.txt"
C=json.load(open(MUD + "_creds.json"))
NAME=sys.argv[1] if len(sys.argv)>1 else C.get("english","aqi")
PWD=C["password"]

def tail(n=260):
    try:
        with open(LOG,encoding="utf-8",errors="ignore") as f:
            t=f.read(); return t[-n:]
    except FileNotFoundError: return ""

def send(s, wait):
    with open(IN,"a",encoding="utf-8") as f: f.write(s+"\n")
    time.sleep(wait)

for pid in os.listdir("/proc"):
    if not pid.isdigit(): continue
    try: argv=[a.decode(errors="ignore") for a in open(f"/proc/{pid}/cmdline","rb").read().split(b"\0") if a]
    except OSError: continue
    if any(a.endswith("mud/session.py") for a in argv):
        try: os.kill(int(pid), signal.SIGTERM)
        except OSError: pass
time.sleep(15)
for f in (IN,LOG):
    try: os.remove(f)
    except FileNotFoundError: pass
subprocess.Popen(["setsid","python3",MUD + "/session.py"],
                 stdout=open("/tmp/mud_daemon.err","w"), stderr=subprocess.STDOUT)
time.sleep(12)

state="menu"; last=""
for i in range(50):
    t=tail()
    if "这里明显的方向" in t:
        print("OK in-game as", NAME); sys.exit(0)
    if "密码错误" in t:
        print("FAIL 密码错误 ->", NAME); sys.exit(2)
    if t==last:
        time.sleep(3); continue
    last=t
    if state=="menu" and "Input 1 for GBK" in t:
        send("2",5); state="name"
    elif state=="name" and "英文名字" in t:
        send(NAME,6); state="pwd"
    elif state=="pwd" and "密码" in t:
        send(PWD,7); state="wait"
    elif state=="wait":
        if "英文名字" in t: state="name"
        elif "SUPPORT" in t: send("ENTER",4); state="done"
    elif state=="done" and ">" in t:
        send("look",5); state="wait2"
    elif state=="wait2":
        if "这里明显的方向" in t:
            print("OK in-game as", NAME); sys.exit(0)
    time.sleep(2)
print("TIMEOUT:", tail(200).replace("\n"," | "))
sys.exit(3)
