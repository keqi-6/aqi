"""群聊策略：观察模式 / 硬限流 / 冷热因子。
参考 Estrella：超限静默不发，不报错；模式按群配置。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

DEFAULT_GROUP = {"mode": "normal", "min_interval": 8, "per_min": 3, "per_hour": 20}
DEFAULT_NEW = {"mode": "observe", "min_interval": 8, "per_min": 3, "per_hour": 20}

def chat_key(group_id="", sender=""):
    """群用 group_id，私聊用 private:<sender>；两者限流互不影响。"""
    g = str(group_id or "").strip()
    return g if g else "private:" + str(sender or "").strip()


def policy(group):
    c = runtime.load("qq_policy", {})
    if str(group).startswith("private:"):
        p = dict(DEFAULT_GROUP); p["per_hour"] = 2
        p.update(c.get("private") or {})
        return p
    p = dict(DEFAULT_NEW if str(group) not in c else DEFAULT_GROUP)
    p.update(c.get(str(group)) or c.get("default") or {})
    return p

def allow(group, proactive=True):
    # 用户主动私聊是对话，不是群发；不套群聊的 min_interval/per_hour。
    if not proactive and str(group).startswith("private:"):
        return True, ""
    p = policy(group)
    if proactive and p.get("mode") == "observe": return False, "观察模式"
    now = time.time()
    d = runtime.load("qq_sent", {})
    sends = [t for t in (d.get(str(group)) or []) if now - t < 3600]
    if sends and now - sends[-1] < p.get("min_interval", 8): return False, "间隔太短"
    if len([t for t in sends if now - t < 60]) >= p.get("per_min", 3): return False, "每分钟上限"
    if len(sends) >= p.get("per_hour", 20): return False, "每小时上限"
    return True, ""

def record(group):
    d = runtime.load("qq_sent", {})
    arr = [t for t in (d.get(str(group)) or []) if time.time() - t < 3600]
    arr.append(time.time()); d[str(group)] = arr[-80:]
    runtime.save("qq_sent", d)

def interject_factor(group):
    """活跃 ×1.5；冷场 ×0.4。"""
    now = time.time()
    last_reply = float(runtime.load("qq_last_reply", {}).get(str(group)) or 0)
    last_msg = float(runtime.load("qq_last_msg", {}).get(str(group)) or 0)
    f = 1.0
    if last_reply and now - last_reply < 1800: f *= 1.5
    if last_msg and now - last_msg > 600: f *= 0.4
    return f

def mark_reply(group):
    d = runtime.load("qq_last_reply", {}); d[str(group)] = time.time(); runtime.save("qq_last_reply", d)
    record(group)

def mark_msg(group):
    d = runtime.load("qq_last_msg", {}); d[str(group)] = time.time(); runtime.save("qq_last_msg", d)
