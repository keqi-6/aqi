"""稳定登录：按屏幕状态推进，直到出现提示符。比死等固定字符串可靠。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json, os, re, sys, time

LOG = "/tmp/mud_session.log"; IN = "/tmp/mud_in.txt"
PWD = json.load(open(MUD + "_creds.json"))["password"]

def tail(n=1200):
    try:
        with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
            s = os.path.getsize(LOG); f.seek(max(0, s - n)); return f.read()
    except FileNotFoundError:
        return ""

def send(s, wait=3.0):
    open(IN, "a", encoding="utf-8").write(s + "\n")
    time.sleep(wait)

def done(t):
    return ("这里明显的方向" in t) or ("【食物】" in t) or t.rstrip().endswith("> ") and "请按回车" not in t

def run(timeout=120):
    end = time.time() + timeout
    step = 0
    while time.time() < end:
        t = tail()
        if "Input 1 for GBK" in t or "Input 1 for GBK" in t[-400:]:
            send("2", 2); step += 1; continue
        if "您的英文名字" in t or "英文名字" in t:
            send("aqik", 3); step += 1; continue
        if "请输入密码" in t or "密码：" in t:
            send(PWD, 4); step += 1; continue
        if "<SUPPORT>" in t or "请按回车进入普通模式" in t:
            send("ENTER", 3); step += 1; continue
        if "这里明显的方向" in t:
            return True
        time.sleep(2)
    return "这里明显的方向" in tail()

if __name__ == "__main__":
    ok = run()
    print("登录成功" if ok else "登录未完成")
    sys.exit(0 if ok else 1)
