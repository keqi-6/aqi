import os, time, threading, subprocess, json
from http.server import BaseHTTPRequestHandler, HTTPServer

SRC = "/opt/QQ/resources/app/app_launcher/napcat/cache/qrcode.png"
ROOT = os.environ.get("AQI_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIG = ROOT + "/qr/big.png"
LOCK = threading.Lock()

PAGE = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>扫码登录 QQ</title><style>
body{font-family:system-ui;background:#0e0e10;color:#eee;padding:16px;max-width:520px;margin:auto;text-align:center}
img{width:100%;max-width:440px;image-rendering:pixelated;background:#fff;padding:10px;border-radius:14px;margin:10px 0}
button{padding:13px 22px;border-radius:10px;border:0;background:#4f8cff;color:#fff;font-size:15px;margin:8px}
button:disabled{background:#2a2a2e;color:#888}
p{color:#9aa0a6;font-size:13.5px;line-height:1.75;text-align:left}
b{color:#fff}
</style></head><body>
<h3 id=tt>正在生成新二维码…</h3>
<img id=q src="/qr.png" alt="二维码">
<div><button id=b onclick="refresh()" disabled>刷新二维码</button></div>
<p><b>码出来之后：</b><br>
1. <b>长按</b>上面的图 → 保存图片<br>
2. 打开手机 QQ → 右上角 <b>+</b> → 扫一扫 → 右下角<b>相册</b> → 选它<br>
3. 手机 QQ 弹「登录确认」→ 允许<br><br>
<span style="color:#ff8a8a">二维码约 2 分钟失效</span>，保存后立刻扫。过期了就再点一次刷新。
</p>
<script>
async function refresh(){
  const b=document.getElementById('b'), t=document.getElementById('tt');
  b.disabled=true; b.textContent='生成中…（约 40 秒）'; t.textContent='正在重启 QQ 生成新码…';
  try{
    const r=await fetch('/refresh'); const j=await r.json();
    if(j.ok){ document.getElementById('q').src='/qr.png?t='+Date.now();
      t.textContent='新码已生成（'+j.t+'）'; b.textContent='再刷新一次'; }
    else { t.textContent='失败：'+(j.err||'未知'); b.textContent='重试'; }
  }catch(e){ t.textContent='请求失败'; b.textContent='重试'; }
  b.disabled=false;
}
window.addEventListener('load',()=>refresh());
</script></body></html>"""

def regen():
    subprocess.run(["pkill","-x","qq"], capture_output=True)
    time.sleep(3)
    try: os.remove(SRC)
    except OSError: pass
    subprocess.Popen(["bash", ROOT + "/scripts/start.sh"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0=time.time()
    while time.time()-t0 < 80:
        if os.path.exists(SRC) and os.path.getsize(SRC) > 200: break
        time.sleep(1.5)
    else:
        return False, "二维码未生成"
    time.sleep(1)
    r=subprocess.run(["python3", ROOT + "/scripts/bigqr.py"], capture_output=True, text=True)
    if r.returncode: return False, "放大失败"
    return True, time.strftime("%H:%M:%S")

class H(BaseHTTPRequestHandler):
    def _b(self, b, ct):
        self.send_response(200); self.send_header("Content-Type",ct)
        self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p=self.path
        if p.startswith("/qr.png"):
            try: self._b(open(BIG,"rb").read(),"image/png")
            except OSError: self._b(b"no qr","text/plain")
        elif p.startswith("/refresh"):
            with LOCK: ok,info=regen()
            self._b(json.dumps({"ok":ok,"t":info} if ok else {"ok":False,"err":info}).encode(),"application/json")
        else:
            self._b(PAGE.encode(),"text/html; charset=utf-8")
    def log_message(self,*a): pass

HTTPServer(("0.0.0.0",8769),H).serve_forever()
