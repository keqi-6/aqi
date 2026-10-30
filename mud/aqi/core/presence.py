"""常驻状态：身体/守护/心跳/QQ 的单一判定，不伪造在线。"""


def compute(body_ok=False, daemon_ok=False, cycle_age_s=None, qq_ok=False,
            room="", last_activity=None):
    body_ok = bool(body_ok)
    daemon_ok = bool(daemon_ok)
    fresh = cycle_age_s is not None and float(cycle_age_s) <= 1800
    if body_ok and daemon_ok and fresh:
        state = "online"
    elif body_ok or daemon_ok:
        state = "partial"
    else:
        state = "offline"
    if state == "online":
        label = "常驻中"
    elif state == "partial":
        label = "部分可用"
    else:
        label = "不在线"
    return {"state": state, "label": label,
            "body_ok": body_ok, "daemon_ok": daemon_ok,
            "cycle_age_s": (int(cycle_age_s) if cycle_age_s is not None else None),
            "heartbeat_fresh": fresh, "qq_ok": bool(qq_ok),
            "room": room or "", "last_activity": last_activity}


def cycle_state(path="/tmp/aqi_mud_cycle.state", max_age=1800, now=None):
    """读取 daemon 的 cycle 状态；只有“最近一次真的成功”才算 online。

    返回 {"ok", "age_s", "reason"}。无文件/坏 JSON/ok=false/过期都失败。
    """
    import json, os, time
    now = time.time() if now is None else float(now)
    if not os.path.exists(path):
        return {"ok": False, "age_s": None, "reason": "no_state"}
    try:
        d = json.load(open(path, encoding="utf-8"))
        age = max(0.0, now - float(d.get("ts") or 0))
        ok = bool(d.get("ok")) and age <= float(max_age)
        return {"ok": ok, "age_s": int(age), "reason": str(d.get("reason") or "")}
    except Exception as e:
        return {"ok": False, "age_s": None, "reason": f"bad_state:{type(e).__name__}"}


def cycle_verdict(ok, reason=""):
    """周期三态：ok（真跑过）/ paused（预算用尽，规格内）/ failed（真故障）。

    daemon 每轮写 {"ok":false,"reason":"budget"} 是「今天不跑了」，不是坏了；
    healthcheck 与她自己的「此刻」都按这三态说话，避免把规格内暂停报成故障。
    来源：用户 10-29 15:07「预算只在推进需要真实样本时重置」。
    """
    if ok:
        return "ok"
    return "paused" if str(reason or "") == "budget" else "failed"


def overall_ok(checks, allowed=()):
    """体检总判定：必须是 bool。

    allowed 是启动宽限项（CLI 登录/AstrBot 重启的 1-90 秒窗口）：
    - 全绿 → True；
    - 有失败且没有宽限 → False；
    - 有失败但失败项都在 allowed 内 → True。
    绝不返回集合/None。来源：2026-10-30 17:01 空 set 导致 status.json 被截断；
    参考 systemd service_enter_dead（失败是明确状态，不是假值）。
    """
    checks = checks or {}
    if all(bool(v) for v in checks.values()):
        return True
    allow = set(allowed or ())
    if not allow:
        return False
    return all(bool(v) for k, v in checks.items() if k not in allow)


def write_json(path, data, ensure_ascii=False, indent=1):
    """原子写 JSON：临时文件成功后 os.replace，失败不破坏旧快照。

    参考 redis@7.2 src/rdb.c:1521-1534：temp-<pid>.rdb → rename。
    体检 status 是 watchdog 的唯一输入；直接 open(path,"w") 会在序列化失败时
    留下半截文件（2026-10-30 17:01 现场）。
    """
    import json as _json
    import os as _os
    tmp = f"{path}.tmp.{_os.getpid()}"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            _json.dump(data, f, ensure_ascii=ensure_ascii, indent=indent)
            f.flush()
            _os.fsync(f.fileno())
        _os.replace(tmp, path)
    except Exception:
        try:
            _os.unlink(tmp)
        except OSError:
            pass
        raise
