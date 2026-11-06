import hashlib, os, urllib.parse, json
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.environ.get("AQI_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = ROOT + "/napcat.env"
ACC = "1802017209"

FORM = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>回退密码</title>
<style>body{font-family:system-ui;background:#0e0e10;color:#eee;padding:24px;max-width:420px;margin:auto}
input{width:100%;padding:13px;margin:10px 0 18px;border-radius:10px;border:1px solid #444;background:#1b1b1e;color:#eee;font-size:16px;box-sizing:border-box}
button{width:100%;padding:14px;border-radius:10px;border:0;background:#3b82f6;color:#fff;font-size:16px}
p{color:#9aa0a6;font-size:13px;line-height:1.7}</style></head><body>
<h3>配置 NapCat 回退密码</h3>
<p>只用于 QQ 登录票据过期时自动重登。密码在内存里算出 MD5 后立即丢弃，磁盘上只留 32 位 MD5，权限 600。</p>
<form method=post action=/save>
<input name=pwd type=password placeholder="QQ 密码" autocomplete=off>
<button>生成并保存</button></form></body></html>"""

DONE = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"></head>
<body style="font-family:system-ui;background:#0e0e10;color:#eee;padding:24px">
<h3>已保存</h3><p style="color:#9aa0a6">MD5 前缀：%s…<br>可以关掉这个页面了。</p></body></html>"""

class H(BaseHTTPRequestHandler):
    def _s(self, body, code=200):
        b = body.encode(); self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self._s(FORM)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        d = urllib.parse.parse_qs(self.rfile.read(n).decode())
        pwd = d.get("pwd", [""])[0]
        if len(pwd) < 6: return self._s("<h3>太短，重填</h3>", 400)
        md5 = hashlib.md5(pwd.encode()).hexdigest()
        with open(ENV, "w") as f:
            f.write(f"NAPCAT_QUICK_ACCOUNT={ACC}\nNAPCAT_QUICK_PASSWORD_MD5={md5}\n")
        os.chmod(ENV, 0o600)
        self._s(DONE % md5[:8])
    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", 8766), H).serve_forever()
