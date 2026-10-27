import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, os, signal, subprocess, sys, time
LOG="/tmp/mud_session.log"; IN="/tmp/mud_in.txt"
C=json.load(open(MUD + "_creds.json")); NAME=C["english"]; PWD=C["password"]
def tail(n=200):
    try:
        t=open(LOG,encoding="utf-8",errors="ignore").read(); return t[-n:]
    except FileNotFoundError: return ""
def send(s,w):
    open(IN,"a").write(s+"\n"); time.sleep(w)
# 起新会话
subprocess.Popen(["setsid","python3",MUD + "/session.py"],
                 stdout=open("/tmp/mud_daemon.err","w"), stderr=subprocess.STDOUT)
time.sleep(12)
for step in range(5):
    t=tail(120)
    if "密码错误" in t:
        print("FAIL 密码错误"); sys.exit(2)
    if "密码" in t: send(PWD,7); continue
    if "英文名字" in t: send(NAME,4); continue
    if "Input 1 for GBK" in t: send("2",4); continue
    if "SUPPORT" in t or "请按回车" in t: send("ENTER",4); continue
    time.sleep(3)
# 看结果
send("look",5)
t=tail(600)
print("RESULT:", "OK" if "这里明显的方向" in t else "FAIL")
print(t[-300:].replace("\n"," | "))
