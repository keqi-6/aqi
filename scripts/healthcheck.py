"""一键体检：进程、端口、登录态、模型、磁盘；异常时告警到 QQ。"""
import os as _os, time as _time
_os.environ['TZ']='Asia/Shanghai'
try: _time.tzset()
except Exception: pass
import json, os, socket, subprocess, sys, time, urllib.request, hashlib

ROOT = _os.environ.get("AQI_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
OUT = os.environ.get("AQI_STATUS_FILE", ROOT + "/status.json")
ALERT_STATE = os.environ.get("AQI_ALERT_STATE", ROOT + "/.alert_state.json")
ADMIN = 1234567890

sys.path.insert(0, ROOT + "/mud")
from aqi.core.presence import overall_ok, write_json

def sh(cmd):
    try: return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15).stdout.strip()
    except Exception: return ""

def port(p):
    s = socket.socket(); s.settimeout(0.8)
    try: return s.connect_ex(("127.0.0.1", p)) == 0
    finally: s.close()

def napcat_login():
    try:
        tok = json.load(open("/opt/QQ/resources/app/app_launcher/napcat/config/webui.json"))["token"]
        h = hashlib.sha256((tok + ".napcat").encode()).hexdigest()
        req = urllib.request.Request("http://127.0.0.1:6099/api/auth/login",
              data=json.dumps({"hash": h}).encode(), headers={"Content-Type": "application/json"})
        cred = json.load(urllib.request.urlopen(req, timeout=5))["data"]["Credential"]
        req2 = urllib.request.Request("http://127.0.0.1:6099/api/QQLogin/CheckLoginStatus",
              data=b"{}", headers={"Content-Type": "application/json", "Authorization": "Bearer " + cred})
        return json.load(urllib.request.urlopen(req2, timeout=5))["data"]
    except Exception as e:
        return {"isLogin": False, "err": str(e)[:50]}

def model_ok():
    try:
        cfg = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
        src = {x["id"]: x for x in cfg["provider_sources"]}["deepseek_source"]
        key = src["key"][0] if isinstance(src["key"], list) else src["key"]
        base = (src.get("api_base") or "https://api.deepseek.com/v1").rstrip("/")
        req = urllib.request.Request(base + "/models", headers={"Authorization": "Bearer " + key})
        return urllib.request.urlopen(req, timeout=8).status == 200
    except Exception:
        return False

def last_err(path, n=300):
    if not os.path.exists(path): return ""
    try:
        lines = open(path, encoding="utf-8", errors="ignore").read().splitlines()[-n:]
        errs = [l for l in lines if "ERROR" in l or "Traceback" in l]
        return errs[-1][:120] if errs else ""
    except Exception:
        return ""

def cli_body():
    """CLI 身体：进程唯一 + 真回房间，才叫活着。"""
    import sys as _sys
    _sys.path.insert(0, ROOT + "/mud")
    try:
        from aqi.core import procs as _procs
        pids = [str(p) for p in _procs.cli_pids()]
    except Exception:
        pids = []
    try:
        from aqi2 import cli as _cli
        probe = _cli.alive(timeout=3)
    except Exception as e:
        probe = {"ok": False, "reason": f"{type(e).__name__}: {e}"}
    return (len(pids) == 1 and bool(probe.get("ok"))), pids, probe


def daemon_uptime_s():
    try:
        return max(0, int(time.time() - float(open("/tmp/aqi_daemon_start").read().strip())))
    except Exception:
        return None


def mud_heartbeat(max_age=1800):
    """daemon 是否“最近一轮真的成功”；不再拿心跳/日志 mtime 冒充。

    daemon.sh 每轮写 /tmp/aqi_mud_cycle.state：
    {"ts":..., "ok":true|false, "reason":"ok|budget|rc=N"}
    """
    import sys
    sys.path.insert(0, ROOT + "/mud")
    from aqi.core import presence
    r = presence.cycle_state("/tmp/aqi_mud_cycle.state", max_age=max_age)
    return bool(r["ok"]), r["age_s"], r["reason"]


def svc_last_error(name="cli"):
    """CLI 子进程日志里的最后原因；读不到就空。"""
    try:
        sys.path.insert(0, ROOT + "/mud")
        import svc
        return svc.last_error(svc.log_path(name))
    except Exception:
        return ""


login = napcat_login()
cli_ok, cli_pids, cli_probe = cli_body()
cli_err = "" if cli_ok else svc_last_error("cli")


def svc_start_age(name="cli"):
    try:
        sys.path.insert(0, ROOT + "/mud")
        import svc
        return svc.start_age(svc.log_path(name))
    except Exception:
        return None


cli_start_age = svc_start_age("cli")
# 刚拉起、还在登录的 CLI 不算故障（窗口 120s）；进程不在或超时仍报红
cli_starting = bool((not cli_ok) and cli_pids
                    and cli_start_age is not None and cli_start_age <= 120)
hb_ok, hb_age, hb_reason = mud_heartbeat()
try:
    sys.path.insert(0, ROOT + "/mud")
    from aqi.core import presence as _presence
    hb_verdict = _presence.cycle_verdict(hb_ok, hb_reason)
except Exception:
    hb_verdict = "ok" if hb_ok else "failed"
up_age = daemon_uptime_s()


def log_age(path):
    try:
        return max(0.0, time.time() - os.path.getmtime(path))
    except Exception:
        return None


checks = {
    "QQ进程": bool(sh("pgrep -x qq")),
    "QQ登录": bool(login.get("isLogin")),
    "AstrBot": port(6185),
    "适配器": port(6199),
    "面板": port(8770),
    "CLI身体": cli_ok,
    "MUD守护": bool(sh("pgrep -f 'daemon[.]sh'")),
    # 预算用尽是规格内暂停（paused），不是故障；只有 failed 才报红
    "MUD周期": hb_verdict != "failed",
    "模型API": model_ok(),
}
# AstrBot 重启时 6185/6199 有 1-3 秒不可用；这段时间不算故障，避免自检误报。
_ast_proc = bool(sh("pgrep -f 'bin/astrbot ru[n]'"))
_ast_age = log_age("/tmp/astrbot.log")
astrbot_starting = bool((not checks["AstrBot"] or not checks["适配器"])
                        and _ast_proc and _ast_age is not None and _ast_age <= 90)
disk = sh("df -h / | tail -1").split()
free_gb = disk[3] if len(disk) > 3 else "?"
mem = sh("free -m | awk '/Mem:/{print $7}'") or "?"
errors = {k: v for k, v in {
    "astrbot": last_err("/tmp/astrbot.log"),
    "mud": last_err("/tmp/mud_session.log"),
    "cli": cli_err,
}.items() if v}

_allowed = set()
if cli_starting:
    _allowed.add("CLI身体")
if astrbot_starting:
    _allowed.update({"AstrBot", "适配器"})
ok = overall_ok(checks, _allowed)
status = {"ok": ok, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "time_epoch": time.time(), "checks": checks,
          "disk_free": free_gb, "mem_avail_mb": mem, "errors": errors,
          "cli_pids": cli_pids, "cli_probe": cli_probe, "cli_error": cli_err,
          "cli_starting": bool(cli_starting),
          "cli_start_age_s": (round(cli_start_age, 1) if cli_start_age is not None else None),
          "astrbot_starting": bool(astrbot_starting),
          "astrbot_log_age_s": (round(_ast_age, 1) if _ast_age is not None else None),
          "mud_cycle_age_s": hb_age, "mud_cycle_reason": hb_reason,
          "mud_cycle_verdict": hb_verdict, "mud_paused_for_budget": hb_verdict == "paused",
          "daemon_uptime_s": up_age,
          "login_phase": login.get("loginPhase", ""), "login_err": login.get("err", "")}
write_json(OUT, status)

print(f"{'检查项':<8} 状态")
for k, v in checks.items():
    if k == "CLI身体" and cli_starting:
        mark = "⏳"
    elif k in ("AstrBot", "适配器") and astrbot_starting:
        mark = "⏳"
    elif k == "MUD周期" and hb_verdict == "paused":
        mark = "⏸ 预算暂停"
    else:
        mark = "✅" if v else "❌"
    print(f"{k:<10} {mark}")
print(f"磁盘剩余 {free_gb} | 可用内存 {mem}MB | 时间 {status['time']}")
if cli_starting:
    print(f"CLI 启动中（{cli_start_age:.0f}s）")
for k, v in errors.items():
    print(f"[{k} 最新错误] {v}")

# 只在状态翻转时告警一次
prev = {}
if os.path.exists(ALERT_STATE):
    try: prev = json.load(open(ALERT_STATE))
    except Exception: prev = {}
if not ok and prev.get("ok", True) and port(3000):
    bad = [k for k, v in checks.items() if not v]
    msg = "【自检异常】" + "、".join(bad) + f"\n时间 {status['time']}"
    if cli_err:
        msg += "\nCLI原因：" + cli_err[:160]
    msg += "\n详见 " + OUT
    try:
        req = urllib.request.Request("http://127.0.0.1:3000/send_private_msg",
            data=json.dumps({"user_id": ADMIN, "message": msg}).encode(),
            headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=8)
        print("已告警到 QQ")
    except Exception as e:
        print("告警失败:", e)
write_json(ALERT_STATE, {"ok": ok, "t": time.time()})
