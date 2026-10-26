"""北大侠客行 MUD 客户端（最小可用）——连接、登录、收发、落盘。"""
import socket, time, re, json, os, datetime

HOST, PORT = "mud.pkuxkx.net", 8080
CRED = "/opt/qqbot/mud_creds.json"
LOGDIR = "/opt/qqbot/mud"


class Mud:
    def __init__(self, account, password):
        self.account = account
        self.password = password
        self.sock = None
        self.buf = ""
        self.started = datetime.datetime.now().strftime("%Y%m%d")
        self.logfile = os.path.join(LOGDIR, f"log-{self.started}.txt")

    def clean(self, b):
        t = b.decode("utf-8", errors="ignore")
        t = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", t)
        t = re.sub(r"\x1b\][^\x07]*\x07", "", t)
        return re.sub(r"[\x00-\x08\x0b-\x1f]", "", t)

    def read(self, timeout=2.0):
        end = time.time() + timeout
        data = b""
        while time.time() < end:
            try:
                chunk = self.sock.recv(8192)
                if not chunk:
                    break
                data += chunk
                end = time.time() + 0.5
            except socket.timeout:
                break
            except (ConnectionAbortedError, ConnectionResetError):
                break
        text = self.clean(data)
        if text.strip():
            with open(self.logfile, "a", encoding="utf-8") as f:
                f.write(text)
        return text

    def send(self, line):
        self.sock.sendall((line + "\n").encode("utf-8"))
        time.sleep(0.7)

    def connect(self):
        self.sock = socket.create_connection((HOST, PORT), timeout=10)
        self.sock.settimeout(1.5)
        self.read(4)
        self.send("2")            # UTF-8
        return self.read(2)

    def login(self, timeout=60):
        """处理登录/注册的常见提示。返回是否成功（看到 'hp' 或 '这里' 之类的场景描述）。"""
        end = time.time() + timeout
        sent_pwd = 0
        while time.time() < end:
            text = self.read(2.5)
            if not text.strip():
                continue
            last = [l.strip() for l in text.splitlines() if l.strip()][-1]
            if "Input 1 for GBK" in text:
                self.send("2"); continue
            if re.search(r"您的英文名字", last):
                self.send(self.account); continue
            if re.search(r"\(yes\)|确定吗", last):
                self.send("yes"); continue
            if re.search(r"密码\s*[:：]?\s*$|再输入一次", last) and sent_pwd < 3:
                self.send(self.password); sent_pwd += 1; continue
            if re.search(r"男性\(m\)|女性\(f\)", last):
                self.send("f"); continue
            if re.search(r"中文名", last):
                self.send("阿栖"); continue
            if "创建太多的新账号" in last:
                raise RuntimeError("IP 限流：今日新账号配额已用尽")
            if re.search(r"这里|客栈|街道|你(站|来)在|【", last):
                return True
        return False

    def close(self):
        try: self.sock.close()
        except Exception: pass


if __name__ == "__main__":
    c = json.load(open(CRED))
    m = Mud("aqik", c["password"])
    m.connect()
    ok = m.login()
    print("登录:", "成功" if ok else "未完成")
    m.close()
