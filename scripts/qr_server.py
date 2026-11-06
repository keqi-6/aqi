import os, time, threading, subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

SRC = "/opt/QQ/resources/app/app_launcher/napcat/cache/qrcode.png"
ROOT = os.environ.get("AQI_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIG = ROOT + "/qr/big.png"
LOCK = threading.Lock()

PAGE = """<html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>扫码登录 QQ</title><style>
body{font-family:system-ui;background:#0e0e10;color:#eee;padding:18px;max-width:520px;margin:auto;text-align:center}
img{width:100%;max-width:420px;image-rendering:pixelated;background:#fff;padding:10px;border-radius:14px;margin:12px 0}
button{padding:12px 20px;border-radius:10px;border:0;background:#4f8cff;color:#fff;font-size:15px;margin:6px}
button:disabled{background:#333;color:#888}
p{color:#9aa0a6;font-size:13.5px;line-height:1.7;text-align:left}
b{color:#eee}
</style></head><body>
<h3>扫码登录</h3>
<img id=q src="/qr.png" alt="二维码">
<div><button id=b onclick="refresh()">刷新二维码</button></div>
<p>
<b>步骤：</b><br>
1. 点「刷新二维码」，等 30–40 秒（要重启 QQ 进程）<br>
2. <b>长按</b>上面这张图 → 保存图片 / 下载图片<br>
3. 打开手机 QQ → 右上角 <b>+</b> → 扫一扫 → 右下角<b>相册</b> → 选刚存的图<br>
4. 手机上会弹「登录确认」，点允许<br><br>
<span style="color:#f0a">二维码 2 分钟左右失效</span>，保存后请立刻扫。
</p>
<script>
async function refresh(){
  const b=document.getElementById('b'); b.disabled=true; b.textContent='生成中…（约 40 秒）';
  try{
    const r=await fetch('/refresh'); const j=await r.json();
    if(j.ok){ document.getElementById('q').src='/qr.png?t='+Date.now(); b.textContent='已刷新，去保存图片'; }
    else b.textContent='失败：'+(j.err||'未知');
  }catch(e){ b.textContent='失败，再点一次'; }
  b.disabled=false;
}
</script></body></html>"""

def regen():
    subprocess.run(["pkill", "-x", "qq"], capture_output=True)
    time.sleep(3)
    if os.path.exists(SRC):
        try: os.remove(SRC)
        except OSError: pass
    subprocess.Popen(["bash", ROOT + "/scripts/start.sh"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    while time.time() - t0 < 75:
        if os.path.exists(SRC) and os.path.getsize(SRC) > 200:
            break
        time.sleep(1.5)
    else:
        return False, "二维码未生成，检查 /tmp/napcat.log"
    time.sleep(1)
    r = subprocess.run(["python3", ROOT + "/scripts/bigqr.py"], capture_output=True, text=True)
    if r.returncode != 0:
        return False, "放大失败"
    return True, time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(SRC)))

class H(BaseHTTPRequestHandler):
    def _html(self, body):
        b = body.encode(); self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def _json(self, obj):
        b = __import__("json").dumps(obj).encode(); self.send_response(200)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/qr.png"):
            try: b = open(BIG, "rb").read()
            except OSError: return self._json({"ok": False, "err": "no qr"})
            self.send_response(200); self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b)
        elif self.path.startswith("/refresh"):
            with LOCK:
                ok, info = regen()
            self._json({"ok": ok, "t": info} if ok else {"ok": False, "err": info})
        else:
            self._html(PAGE)
    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", 8767), H).serve_forever()
