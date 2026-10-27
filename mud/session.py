"""保持长连接的 MUD 会话：输出写日志，输入从队列文件读。"""
import socket, time, re, os, select, sys

HOST, PORT = "mud.pkuxkx.net", 8080
LOG = "/tmp/mud_session.log"
IN = "/tmp/mud_in.txt"

s = socket.create_connection((HOST, PORT), timeout=10)
s.setblocking(False)
open(LOG, "w").close()
open(IN, "w").close()
pos = 0
last = time.time()

def clean(b):
    t = b.decode("utf-8", errors="ignore")
    t = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", t)
    t = re.sub(r"\x1b\][^\x07]*\x07", "", t)
    return re.sub(r"[\x00-\x08\x0b-\x1f]", "", t)

while True:
    r, _, _ = select.select([s], [], [], 0.3)
    if r:
        try:
            data = s.recv(8192)
            if not data: break
            txt = clean(data)
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(txt)
            last = time.time()
        except Exception:
            break

    # 心跳：长时间收不到任何数据，说明连接已死（半开），退出让保活重连
    if time.time() - last > 150:
        sys.exit(2)

    if os.path.exists(IN):
        with open(IN, "r", encoding="utf-8") as f:
            f.seek(pos)
            new = f.read()
            pos = f.tell()
        for line in new.splitlines():
            if line == "ENTER":
                s.sendall(b"\n")
                with open(LOG,"a",encoding="utf-8") as f: f.write("\n>>> [回车]\n")
                time.sleep(1.2); continue
            if line.strip() == "": continue
            try:
                if line.startswith("SLEEP "):
                    time.sleep(float(line.split()[1])); continue
                s.sendall((line + "\n").encode("utf-8"))
                with open(LOG, "a", encoding="utf-8") as f:
                    f.write(f"\n>>> {line}\n")
            except Exception:
                sys.exit(0)
            time.sleep(1.6)
    time.sleep(0.2)
