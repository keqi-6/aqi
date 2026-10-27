import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, time
LOG="/tmp/mud_session.log"; IN="/tmp/mud_in.txt"
C=json.load(open(MUD + "_creds.json")); NAME=C["english"]; PWD=C["password"]
def tail(n=200):
    try: return open(LOG,encoding="utf-8",errors="ignore").read()[-n:]
    except FileNotFoundError: return ""
def send(s,w=4):
    open(IN,"a").write(s+"\n"); time.sleep(w)
for i in range(6):
    t=tail(150)
    if "密码错误" in t: print("FAIL 密码错误"); break
    if "Input 1 for GBK" in t: send("2",4); print("sent 2"); continue
    if "密码" in t: send(PWD,7); print("sent pwd"); continue
    if "英文名字" in t: send(NAME,4); print("sent name"); continue
    if "SUPPORT" in t or "请按回车" in t: send("ENTER",4); print("sent ENTER"); continue
    time.sleep(2)
send("look",6)
t=tail(600)
print("OK" if "这里明显的方向" in t else "未进游戏")
print(t[-260:].replace("\n"," | "))
