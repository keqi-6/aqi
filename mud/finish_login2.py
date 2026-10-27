"""按"日志中最后一次出现的提示"决定动作，彻底避免被历史文本误导。"""
import json, os, signal, subprocess, sys, time
LOG="/tmp/mud_session.log"; IN="/tmp/mud_in.txt"
C=json.load(open("/opt/qqbot/mud_creds.json")); NAME=C["english"]; PWD=C["password"]

def full():
    try: return open(LOG,encoding="utf-8",errors="ignore").read()
    except FileNotFoundError: return ""

def alive():
    for pid in os.listdir("/proc"):
        if not pid.isdigit(): continue
        try: argv=[a.decode(errors="ignore") for a in open(f"/proc/{pid}/cmdline","rb").read().split(b"\0") if a]
        except OSError: continue
        if any(a.endswith("mud/session.py") for a in argv): return True
    return False

def send(s,w):
    open(IN,"a").write(s+"\n"); time.sleep(w)

_was_alive = alive()
if not _was_alive:
    try: os.remove(IN)
    except FileNotFoundError: pass
if not _was_alive:
    subprocess.Popen(["setsid","python3","/opt/qqbot/mud/session.py"],
                     stdout=open("/tmp/mud_daemon.err","w"), stderr=subprocess.STDOUT)
    time.sleep(22)

PROMPTS = [("Input 1 for GBK", "2", "menu"),
           ("英文名字", NAME, "name"),
           ("密码：", PWD, "pwd"),
           ("赶出去", "y", "takeover"),
           ("(y/n)", "y", "yn"),
           ("SUPPORT", "ENTER", "enter")]
acted = set()
for i in range(60):
    t = full()
    if "这里明显的方向" in t[-1200:]:
        print("OK in-game"); sys.exit(0)
    err_i = t.rfind("密码错误")
    best = None
    for kw, act, tag in PROMPTS:
        j = t.rfind(kw)
        if j >= 0 and (best is None or j > best[0]):
            best = (j, kw, act, tag)
    if best:
        j, kw, act, tag = best
        if err_i > j:
            print("FAIL 密码错误"); sys.exit(2)
        key = f"{tag}@{j}"
        if key in acted:
            time.sleep(2); continue
        acted.add(key)
        print("act:", tag)
        send(act, 6); continue
    time.sleep(3)
send("look", 6)
print("OK" if "这里明显的方向" in full()[-1200:] else "TIMEOUT")
