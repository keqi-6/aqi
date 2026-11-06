import json, os, socket, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT = os.environ.get("AQI_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/mud")

WEBUI = "/opt/QQ/resources/app/app_launcher/napcat/config/webui.json"
NAPCAT_TOKEN = json.load(open(WEBUI)).get("token", "")

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=kw.pop("timeout", 20), **kw)

def port_open(p):
    s = socket.socket(); s.settimeout(0.6)
    try: return s.connect_ex(("127.0.0.1", p)) == 0
    finally: s.close()

def qq_running():
    return bool(run(["pgrep", "-x", "qq"]).stdout.strip())

def astrbot_pids():
    pids = []
    for pid in os.listdir("/proc"):
        if not pid.isdigit(): continue
        try: argv = [a.decode(errors="ignore") for a in open(f"/proc/{pid}/cmdline","rb").read().split(b"\0") if a]
        except OSError: continue
        if not argv: continue
        base = os.path.basename(argv[0])
        if (base.startswith("python") and any("astrbot" in a for a in argv[:2])) or base == "astrbot":
            pids.append(pid)
    return pids

def napcat_login():
    try:
        import hashlib
        h = hashlib.sha256((NAPCAT_TOKEN + ".napcat").encode()).hexdigest()
        req = urllib.request.Request("http://127.0.0.1:6099/api/auth/login",
              data=json.dumps({"hash": h}).encode(), headers={"Content-Type": "application/json"})
        cred = json.load(urllib.request.urlopen(req, timeout=4))["data"]["Credential"]
        req2 = urllib.request.Request("http://127.0.0.1:6099/api/QQLogin/CheckLoginStatus",
              data=b"{}", headers={"Content-Type": "application/json", "Authorization": "Bearer " + cred})
        d = json.load(urllib.request.urlopen(req2, timeout=4))["data"]
        return {"ok": bool(d.get("isLogin")), "phase": d.get("loginPhase", ""), "uin": ""}
    except Exception as e:
        return {"ok": False, "phase": "unknown", "err": str(e)[:60]}

def aqi_presence(qq_ok=False):
    body, room = False, ""
    try:
        from aqi2 import cli
        r = cli.alive(timeout=2)
        body = bool(r.get("ok")); room = r.get("room") or ""
    except Exception:
        pass
    daemon = bool(run(["pgrep", "-f", "daemon[.]sh"]).stdout.strip())
    age = None
    for p in ("/tmp/aqi_mud_cycle.heartbeat", "/tmp/mud_cycle.log"):
        if os.path.exists(p):
            age = max(0.0, time.time() - os.path.getmtime(p)); break
    try:
        from aqi.core.presence import compute
        return compute(body_ok=body, daemon_ok=daemon, cycle_age_s=age,
                       qq_ok=qq_ok, room=room)
    except Exception as e:
        return {"state": "offline", "label": "状态不可读", "err": str(e)[:60]}


def status():
    q = qq_running(); a = bool(astrbot_pids())
    login = napcat_login() if q else {"ok": False, "phase": "stopped"}
    return {
        "qq": {"running": q, "login": login},
        "astrbot": {"running": a, "webui": port_open(6185), "adapter": port_open(6199), "pids": astrbot_pids()},
        "aqi": aqi_presence(qq_ok=bool(login.get("ok"))),
        "time": time.strftime("%H:%M:%S"),
    }

def start_qq():
    if qq_running(): return "QQ 已在运行"
    subprocess.Popen(["bash", ROOT + "/scripts/start.sh"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return "正在启动 QQ（约 20 秒）"

def stop_qq():
    run(["pkill", "-x", "qq"]); return "已停止 QQ"

def start_astrbot():
    if astrbot_pids(): return "AstrBot 已在运行"
    env = dict(os.environ); env["PATH"] = os.path.expanduser("~/.local/bin") + ":" + env.get("PATH", "")
    subprocess.Popen(["astrbot", "run"], cwd="/opt/astrbot", env=env,
                     stdout=open("/tmp/astrbot.log", "a"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    return "正在启动 AstrBot（约 15 秒）"

def stop_astrbot():
    for p in astrbot_pids():
        try: os.kill(int(p), 9)
        except OSError: pass
    return "已停止 AstrBot"

ACTIONS = {"start_qq": start_qq, "stop_qq": stop_qq, "start_astrbot": start_astrbot,
           "stop_astrbot": stop_astrbot,
           "restart_qq": lambda: (stop_qq(), time.sleep(1), start_qq())[-1],
           "restart_astrbot": lambda: (stop_astrbot(), time.sleep(1), start_astrbot())[-1],
           "start_all": lambda: (start_qq(), start_astrbot())[-1]}

PAGE = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>机器人控制台</title><link rel="manifest" href="/manifest.json"><meta name="theme-color" content="#0d0d0f"><style>
:root{color-scheme:dark}
body{font-family:system-ui,-apple-system,sans-serif;background:#0d0d0f;color:#eee;margin:0;padding:18px;max-width:560px;margin:auto}
h2{font-size:17px;margin:0 0 14px;color:#fff}
.card{background:#16161a;border:1px solid #24242a;border-radius:16px;padding:16px;margin-bottom:12px}
.row{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}
.name{font-size:15px;font-weight:600}
.dot{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:7px;vertical-align:1px}
.on{background:#2ecc71;box-shadow:0 0 8px #2ecc7155}.off{background:#555}.warn{background:#f1c40f}
.meta{font-size:12.5px;color:#8b8b93;line-height:1.6}
button{border:0;border-radius:11px;padding:11px 15px;font-size:14px;color:#fff;background:#2a2a31;margin:4px 6px 4px 0;cursor:pointer}
button:active{opacity:.65}
.primary{background:#3b82f6}.danger{background:#7f2d2d}.ok{background:#1f6b45}
a{color:#7aa2ff;text-decoration:none;font-size:13.5px}
a:active{opacity:.7}
#msg{font-size:13px;color:#8fd;min-height:18px;margin-top:8px}
</style></head><body>
<h2>机器人控制台</h2>

<div class="card">
  <div class="row"><span class="name"><span id="qdot" class="dot off"></span>QQ（NapCat）</span><span class="meta" id="qup"></span></div>
  <div class="meta" id="qmeta">查询中…</div>
  <div style="margin-top:10px">
    <button class="primary" onclick="act('start_qq')">启动</button>
    <button onclick="act('stop_qq')">停止</button>
    <button onclick="act('restart_qq')">重启</button>
  </div>
</div>

<div class="card">
  <div class="row"><span class="name"><span id="adot" class="dot off"></span>AstrBot</span><span class="meta" id="aup"></span></div>
  <div class="meta" id="ameta">查询中…</div>
  <div style="margin-top:10px">
    <button class="primary" onclick="act('start_astrbot')">启动</button>
    <button onclick="act('stop_astrbot')">停止</button>
    <button onclick="act('restart_astrbot')">重启</button>
  </div>
</div>

<div class="card">
  <div class="row"><span class="name"><span id="aqidot" class="dot off"></span>阿栖（常驻）</span><span class="meta" id="aqiup"></span></div>
  <div class="meta" id="aqimeta">查询中…</div>
</div>

<div class="card">
  <div style="margin-bottom:8px"><button class="ok" onclick="act('start_all')">一键全部启动</button></div>
  <div><a href="http://127.0.0.1:6185" target="_blank">AstrBot 控制台（人格/插件/模型）</a></div>
  <div style="margin-top:6px"><a href="http://127.0.0.1:6099/webui" target="_blank">NapCat 控制台（QQ 登录）</a></div>
</div>
<div id="msg"></div>

<script>
async function refresh(){
  try{
    const r = await fetch('/api/status'); const s = await r.json();
    const q = s.qq, a = s.astrbot, p = s.aqi || {};
    document.getElementById('aqidot').className = 'dot ' + (p.state === 'online' ? 'on' : (p.state === 'partial' ? 'warn' : 'off'));
    document.getElementById('aqiup').textContent = p.label || '未知';
    document.getElementById('aqimeta').textContent = (p.room ? ('身体在 ' + p.room) : '身体不可达')
      + (p.cycle_age_s != null ? (' · 上一轮 ' + p.cycle_age_s + 's 前') : ' · 无心跳');
    document.getElementById('qdot').className = 'dot ' + (q.running ? (q.login.ok ? 'on' : 'warn') : 'off');
    document.getElementById('qup').textContent = q.running ? (q.login.ok ? '在线' : '已启动/未登录') : '未运行';
    document.getElementById('qmeta').textContent = q.running
      ? ('登录状态: ' + (q.login.ok ? '已登录' : (q.login.phase || '等待二维码')))
      : '进程未运行';
    document.getElementById('adot').className = 'dot ' + (a.running ? (a.adapter ? 'on' : 'warn') : 'off');
    document.getElementById('aup').textContent = a.running ? (a.adapter ? '已连接 QQ' : '运行中/未接上 QQ') : '未运行';
    document.getElementById('ameta').textContent = a.running
      ? ('控制台: ' + (a.webui ? '可访问' : '未响应') + ' · 适配器: ' + (a.adapter ? '已连接' : '未连接'))
      : '进程未运行';
  }catch(e){}
}
async function act(k){
  const m = document.getElementById('msg'); m.textContent = '执行中…';
  try{ const r = await fetch('/api/action?do=' + k); const j = await r.json(); m.textContent = j.msg || '完成'; }
  catch(e){ m.textContent = '操作失败'; }
  setTimeout(refresh, 1200);
}
let autoDone=false;
async function autoStart(){
  if(autoDone) return; autoDone=true;
  try{
    const s=await (await fetch('/api/status')).json();
    if(!s.qq.running || !s.astrbot.running){
      document.getElementById('msg').textContent='服务未运行，正在自动启动（约 40 秒）…';
      await fetch('/api/action?do=start_all');
      setTimeout(refresh,2000);
    }
  }catch(e){}
}
refresh(); autoStart(); setInterval(refresh, 4000);
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def _send(self, body, ct="application/json"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(200); self.send_header("Content-Type", ct)
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/api/status"):
            self._send(json.dumps(status(), ensure_ascii=False))
        elif self.path.startswith("/manifest.json"):
            self._send(json.dumps({
                "name":"机器人控制台","short_name":"机器人","start_url":"/","display":"standalone",
                "background_color":"#0d0d0f","theme_color":"#0d0d0f",
                "icons":[{"src":"/icon.png","sizes":"192x192","type":"image/png","purpose":"any maskable"}]
            }, ensure_ascii=False), "application/manifest+json")
        elif self.path.startswith("/icon.png"):
            try: self._send(open(ROOT + "/icon.png","rb").read(), "image/png")
            except OSError: self._send(b"", "image/png")
        elif self.path.startswith("/api/action"):
            q = self.path.split("do=")[-1]
            fn = ACTIONS.get(q)
            self._send(json.dumps({"msg": fn() if fn else "未知操作"}, ensure_ascii=False))
        else:
            self._send(PAGE, "text/html; charset=utf-8")
    def log_message(self, *a): pass

ThreadingHTTPServer(("0.0.0.0", 8770), H).serve_forever()
