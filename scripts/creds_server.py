import json, os, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.environ.get("AQI_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FORM = """<html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>QQ 登录信息</title><style>body{font-family:system-ui;background:#111;color:#eee;padding:24px;max-width:420px;margin:auto}
input{width:100%;padding:12px;margin:8px 0 18px;border-radius:10px;border:1px solid #444;background:#1b1b1b;color:#eee;font-size:16px}
button{width:100%;padding:14px;border-radius:10px;border:0;background:#4f8cff;color:#fff;font-size:16px}
p{color:#aaa;font-size:13px;line-height:1.6}</style></head><body>
<h3>给小号登录用</h3>
<p>只写到本机 creds.json（仓库根目录），不会发到任何外部网络，也不进聊天记录。</p>
<form method=post action=/save>
<label>QQ 号</label><input name=qq inputmode=numeric autocomplete=off>
<label>密码</label><input name=pwd type=password autocomplete=off>
<button>提交</button></form></body></html>"""

DONE = "<html><head><meta charset=utf-8></head><body style='font-family:system-ui;background:#111;color:#eee;padding:24px'><h3>已收到</h3><p>可以关闭这个页面了，回到对话里告诉我一声。</p></body></html>"

class H(BaseHTTPRequestHandler):
    def _send(self, body, code=200):
        b = body.encode()
        self.send_response(code); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        self._send(FORM)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        d = urllib.parse.parse_qs(self.rfile.read(n).decode())
        qq = d.get("qq", [""])[0].strip(); pwd = d.get("pwd", [""])[0]
        if not qq.isdigit() or len(pwd) < 6:
            return self._send("<h3>格式不对，返回重填</h3>", 400)
        with open(ROOT + "/creds.json", "w") as f:
            json.dump({"qq": qq, "pwd": pwd}, f)
        os.chmod(ROOT + "/creds.json", 0o600)
        self._send(DONE)
    def log_message(self, *a):
        pass

HTTPServer(("127.0.0.1", 8766), H).serve_forever()
