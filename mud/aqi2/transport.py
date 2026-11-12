"""aqi2 CLI：连接、登录、发送、提示符。不解析游戏内容。"""
import codecs, json, os, re, select, socket, time
from aqi.core.paths import MUD_LOG, credential_paths

LOG = MUD_LOG
HOST, PORT = "mud.pkuxkx.net", 8080


class BodyDisconnected(RuntimeError):
    """MUD TCP 身体已断；调用方不得自动重放写命令。"""
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]|\x1b\][^\x07]*\x07")
PROMPT = re.compile(r"(?m)^>\s*$")

# 登录判据：不维护“欢迎语/出口行”短语表，而是问解析层——这段回显里
# 能不能真的读出一个房间？和 cli.alive 的判活口径一致（拿到房间才算活着）。
def room_in(text):
    """这段回显是否已经能解析出一个房间（与 live 同一套格式解析）。"""
    try:
        from aqi.body import parse as _ap
        return str((_ap.look(str(text or "")) or {}).get("room") or "")
    except Exception:
        return ""


class MudCLI:
    def __init__(self, host=HOST, port=PORT, login=True):
        self.host, self.port = host, port
        self.sock = None
        self.buf = ""
        self.connected = False
        self.logged_in = False
        self.auto_login = login
        self.last_error = ""
        self.last_ok_at = 0.0
        self._decoder = codecs.getincrementaldecoder("gbk")("replace")

    @property
    def state(self):
        if not self.connected:
            return "disconnected"
        if self.auto_login and not self.logged_in:
            return "connected"
        return "ready"

    def health(self):
        return {"state": self.state, "connected": bool(self.connected),
                "logged_in": bool(self.logged_in), "last_ok_at": self.last_ok_at,
                "last_error": self.last_error}

    def _drop(self, reason=""):
        self.last_error = str(reason or self.last_error or "disconnected")[:200]
        try:
            if self.sock is not None:
                self.sock.close()
        except Exception:
            pass
        self.sock = None
        self.connected = False
        self.logged_in = False
        self.buf = ""

    def connect(self, timeout=15):
        if self.connected: return
        try:
            self.sock = socket.create_connection((self.host, self.port), timeout=timeout)
            self.sock.setblocking(False)
            self.connected = True
            self.buf = ""
            if self.auto_login: self.login(timeout)
            self.last_ok_at = time.time()
            self.last_error = ""
        except Exception as e:
            self._drop(f"connect: {type(e).__name__}: {e}")
            raise

    def _recv(self, seconds=0.3):
        r, _, _ = select.select([self.sock], [], [], seconds)
        if not r: return ""
        try:
            data = self.sock.recv(8192)
        except BlockingIOError:
            return ""
        except OSError as e:
            self._drop(f"recv: {type(e).__name__}: {e}")
            raise BodyDisconnected(self.last_error)
        if not data:
            self._drop("peer closed")
            return ""
        # 首屏 GBK；选 2 后服务器切 UTF-8。增量解码，避免多字节被块边界切坏。
        txt = self._decoder.decode(data)
        txt = ANSI.sub("", txt)
        txt = re.sub(r"[\x00-\x08\x0b-\x1f]", "", txt)
        self.buf += txt
        return txt

    def read_until(self, pred, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            self._recv(0.2)
            if pred(self.buf):
                return self.buf
            if not self.connected:
                break
        return self.buf

    def receive_idle(self):
        """读现有连接的一个可用片段；不等prompt、不发送、不重连。

        buf属于同步命令；空闲片段单独交给宿主保存，增量解码器保留跨包字符。
        """
        if not self.connected or self.sock is None:
            return ""
        self.buf = ""
        try:
            return self._recv(0)
        finally:
            self.buf = ""

    def read_prompt(self, timeout=15):
        return self.read_until(lambda b: bool(PROMPT.search(b)), timeout)

    def _send_raw(self, line):
        if not self.connected: self.connect()
        self.buf = ""
        try:
            self.sock.sendall((line + "\n").encode("utf-8"))
        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            self._drop(f"send: {type(e).__name__}: {e}")
            raise BodyDisconnected(self.last_error)

    def login(self, timeout=20):
        """按服务器提示登录；密码只在内存里，不写日志。"""
        MUD = os.environ.get("AQI_MUD") or os.path.join(os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud")
        self.connect()
        self.read_until(lambda b: "Input 1 for GBK" in b or "GBK" in b or "UTF8" in b
                        or "英文名字" in b or "您的英文名字" in b, 10)
        if "GBK" in self.buf or "UTF8" in self.buf:
            self._send_raw("2")
            self._decoder = codecs.getincrementaldecoder("utf-8")("replace")
            self.read_until(lambda b: "您的英文名字" in b or "英文名字" in b or "密码" in b, 10)
        creds = {}
        for p in credential_paths():
            try:
                creds = json.load(open(p, encoding="utf-8")); break
            except Exception:
                continue
        if not creds or not creds.get("english") or not creds.get("password"):
            raise RuntimeError("没有 MUD 凭据，无法自动登录")
        if "您的英文名字" in self.buf or "英文名字" in self.buf:
            self._send_raw(str(creds.get("english") or ""))
            self.read_until(lambda b: "密码" in b, 8)
        if "密码" in self.buf:
            self._send_raw(str(creds.get("password") or ""))
            self.read_until(lambda b: room_in(b) or "赶出去" in b or "(y/n)" in b or PROMPT.search(b), 15)
        for _ in range(3):
            b = self.buf
            if room_in(b):
                self.logged_in = True; break
            if "密码错误" in b:
                raise RuntimeError("MUD 密码错误")
            if "<SUPPORT>" in b or "支持MXP" in b:
                # 普通模式：直接回车，别发命令
                self._send_raw("")
                self.read_until(lambda x: room_in(x) or PROMPT.search(x), 10)
                continue
            if "赶出去" in b or "(y/n)" in b:
                self._send_raw("y")
                self.read_until(lambda x: room_in(x) or PROMPT.search(x), 10)
                continue
            break
        if not self.logged_in:
            self._send_raw("look")
            self.read_prompt(8)
            self.logged_in = room_in(self.buf)
        if not self.logged_in:
            # 半开连接不能留：下一次 send() 会在旧会话上等登录提示，甚至把
            # 账号密码发进已经进游戏的回显。失败就丢弃，下一次走全新 TCP。
            self._drop("MUD 登录未完成")
            raise RuntimeError("MUD 登录未完成")

    def _settle_climb(self, seconds=12):
        """特殊移动会先回提示符、约 10s 后才发到达消息；有界读后续，不 sleep。"""
        end = time.time() + float(seconds)
        quiet = 0.0
        while time.time() < end:
            r, _, _ = select.select([self.sock], [], [], 0.5)
            if not r:
                quiet += 0.5
                if quiet >= 3.0:
                    break
                continue
            quiet = 0.0
            self._recv(0.2)
            if any(k in self.buf for k in ("爬了上来", "爬上来了", "爬到谷底", "爬到了谷底")):
                # 已读到房间行/到达语，再给半秒收尾
                r2, _, _ = select.select([self.sock], [], [], 0.5)
                if r2:
                    self._recv(0.2)
                break
        return self.buf

    def send(self, cmd, timeout=12):
        try:
            if not self.connected:
                self.connect()
            elif self.auto_login and not self.logged_in:
                self.login()
            self._send_raw(str(cmd))
            raw = self.read_prompt(timeout)
            if str(cmd).strip().lower().startswith("climb"):
                raw = self._settle_climb(12)
            elif not (PROMPT.search(raw) or "未完继续" in raw or "下一页" in raw):
                # 读到超时也没有 prompt：命令可能已到达服务器，结果未知。
                # 标断线、不更新 last_ok_at、绝不自动重放。
                self._drop(f"timeout: no prompt after {str(cmd)[:40]}")
                raise BodyDisconnected(self.last_error)
        except BodyDisconnected:
            raise
        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            self._drop(f"send: {type(e).__name__}: {e}")
            raise BodyDisconnected(self.last_error)
        if not self.connected:
            # 写命令可能已经到达服务器；结果未知，绝不自动重发。
            raise BodyDisconnected(self.last_error or "connection lost after command")
        self.last_ok_at = time.time()
        self.last_error = ""
        try:
            with open(LOG, "a", encoding="utf-8") as f:
                f.write("\n>>> " + str(cmd) + "\n" + raw)
        except Exception:
            pass
        return raw

    def send_paged(self, cmd, timeout=20, max_pages=12):
        """发命令并翻完 MUD pager。"""
        raw = self.send(cmd, timeout=timeout)
        for _ in range(max_pages):
            if "未完继续" not in raw and "下一页" not in raw:
                break
            self._send_raw("")
            chunk = self.read_until(lambda b: ">" in b or "未完继续" in b or "下一页" in b, 6)
            raw += chunk
        if ">" not in raw[-20:]:
            try:
                self._send_raw("q")
                raw += self.read_until(lambda b: ">" in b, 3)
            except Exception:
                pass
        return raw

    def close(self):
        self._drop("closed")

    def disconnect_once(self, timeout=2):
        """仅在现有已登录连接尝试一次quit；拒绝/超时也关闭TCP，不重连。"""
        attempted, server_closed, error = False, not self.connected, ""
        try:
            if self.connected and self.logged_in:
                attempted = True
                self._send_raw("quit")
                self.read_until(lambda _: not self.connected, timeout=timeout)
                server_closed = not self.connected
        except Exception as e:
            error = type(e).__name__
        finally:
            self.close()
        return {"quit_attempted": attempted, "server_closed": server_closed,
                "socket_closed": not self.connected, "error": error}
