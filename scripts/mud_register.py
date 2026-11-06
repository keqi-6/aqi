import os, socket, time, re, json

HOST, PORT = "mud.pkuxkx.net", 8080
ROOT = os.environ.get("AQI_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRED = ROOT + "/mud_creds.json"
c = json.load(open(CRED)); PWD = c["password"]

EN_CAND = ["a_qi", "aqi_x", "axiaoqi", "aqiq", "qi_a"]
CN_CAND = ["阿栖", "小栖", "栖", "阿栖儿"]
en_i = cn_i = 0

s = socket.create_connection((HOST, PORT), timeout=10)
s.settimeout(2.0)
log = []

def clean(b):
    t = b.decode("utf-8", errors="ignore")
    t = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", t)
    t = re.sub(r"\x1b\][^\x07]*\x07", "", t)
    return re.sub(r"[\x00-\x08\x0b-\x1f]", "", t)

def read(t=3.0):
    buf = b""; end = time.time() + t
    while time.time() < end:
        try:
            x = s.recv(8192)
            if not x: break
            buf += x; end = time.time() + 0.7
        except socket.timeout:
            break
        except (ConnectionAbortedError, ConnectionResetError) as e:
            log.append(f"\n[连接中断: {e}]\n"); break
    txt = clean(buf); log.append(txt); return txt

def send(v, note):
    try:
        s.sendall((v + "\n").encode("utf-8"))
        log.append(f"\n>>> [{note}] {v}\n"); time.sleep(1.1)
    except OSError as e:
        print("发送失败:", e)

ctx = None
deadline = time.time() + 200
started = completed = False

while time.time() < deadline:
    txt = read(3.5)
    if not txt.strip():
        continue
    tail = txt[-400:]
    if "Input 1 for GBK" in tail:
        send("2", "编码"); continue
    if re.search(r"英文名字", tail) and not started:
        started = True; send("new", "新建"); continue
    if "(yes)" in tail or "同意玩家须知" in tail:
        send("yes", "同意"); continue
    if "已被注册" in tail or "已经被注册" in tail:
        if ctx == "en":
            en_i += 1
            if en_i < len(EN_CAND): send(EN_CAND[en_i], f"换英文名{en_i+1}")
        elif ctx == "cn":
            cn_i += 1
            if cn_i < len(CN_CAND): send(CN_CAND[cn_i], f"换中文名{cn_i+1}")
        continue
    if re.search(r"英文姓名|英文名", tail):
        ctx = "en"; send(EN_CAND[en_i], "英文名"); continue
    if re.search(r"中文名", tail):
        ctx = "cn"; send(CN_CAND[cn_i], "中文名"); continue
    if "密码" in tail:
        ctx = "pwd"; send(PWD, "密码"); continue
    if "性别" in tail:
        ctx = "sex"; send("女性", "性别"); completed = True; continue
    if "天资" in tail or "天赋" in tail:
        send("", "回车"); continue

final = read(4)
s.close()
open("/tmp/mud_register.log", "w", encoding="utf-8").write("".join(log))
print("英文名:", EN_CAND[en_i] if en_i < len(EN_CAND) else "用尽")
print("中文名:", CN_CAND[cn_i] if cn_i < len(CN_CAND) else "用尽")
print("=== 最后输出 ===")
print((final or "".join(log))[-700:])
