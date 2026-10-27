"""登录 v3：按"当前提示"推进，每个提示只答一次；成功判据是看到房间描述。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, os, signal, subprocess, sys, time

LOG="/tmp/mud_session.log"; IN="/tmp/mud_in.txt"
C=json.load(open(MUD + "_creds.json"))
NAME=C["english"]; PWD=C["password"]

def text():
    try:
        with open(LOG,encoding="utf-8",errors="ignore") as f: return f.read()
    except FileNotFoundError: return ""

def send(s, wait=4):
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

answered=set()
sent_look=0
for i in range(60):
    t=text(); tail=t[-700:]
    if "这里明显的方向" in tail:
        print("OK in-game as", NAME); sys.exit(0)
    if "密码错误" in tail:
        print("FAIL 密码错误"); sys.exit(2)
    if "Input 1 for GBK" in tail and "menu" not in answered:
        answered.add("menu"); send("2",4); continue
    if "英文名字" in tail and "name" not in answered:
        answered.add("name"); send(NAME,5); continue
    if "密码" in tail and "pwd" not in answered and "密码错误" not in tail:
        answered.add("pwd"); send(PWD,6); continue
    if "<SUPPORT>" in tail and "support" not in answered:
        answered.add("support"); send("ENTER",4); continue
    if "重新连线完毕" in tail or answered:
        if sent_look < 4:
            sent_look += 1; send("look",5); continue
    time.sleep(2)
print("TIMEOUT:", text()[-200:].replace("\n"," | "))
sys.exit(3)
