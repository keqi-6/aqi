"""常驻状态：身体/守护/心跳/QQ 的单一判定，不伪造在线。"""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
import json
import os
import time
from aqi.core.paths import rt

LIFECYCLE = rt("lifecycle.json")
_RUN = ContextVar("aqi_controlled_run", default=None)
_FINISH = ContextVar("aqi_finishing_activity", default=False)


class RunStopped(BaseException):
    """宿主取消信号；不能被业务 except Exception 当成普通降级吞掉。"""
    def __init__(self, reason, detail=""):
        self.reason, self.detail = reason, str(detail)[:160]
        self.saved = False
        super().__init__(reason + (": " + self.detail if self.detail else ""))


def lifecycle_read():
    try:
        with open(LIFECYCLE, encoding="utf-8") as f:
            value = json.load(f)
    except FileNotFoundError:
        return {"state": "idle", "reason": "not_started"}
    if not isinstance(value, dict) or value.get("state") not in (
            "idle", "running", "paused", "completed", "failed"):
        raise ValueError("invalid lifecycle state")
    return value


def lifecycle_write(state, reason, **details):
    value = {"state": state, "reason": reason, "ts": time.time(), **details}
    os.makedirs(os.path.dirname(LIFECYCLE), exist_ok=True)
    write_json(LIFECYCLE, value)
    return value


def active():
    return _RUN.get() is not None


def purpose():
    return "finish" if active() and _FINISH.get() else "normal"


@contextmanager
def run_scope(world, save):
    token = _RUN.set({"world": world, "save": save})
    try:
        yield
    finally:
        _RUN.reset(token)


def checkpoint():
    ctx = _RUN.get()
    if ctx is not None:
        try:
            ctx["save"]()
        except Exception as e:
            raise RunStopped("storage_fault", type(e).__name__) from e


def transport_event(cmd, stage, raw="", error=""):
    ctx = _RUN.get()
    if ctx is not None:
        ctx["world"]["transport_pending"] = {
            "cmd": cmd, "stage": stage, "raw": str(raw), "error": str(error),
            "known": False, "ok": False, "at": time.time()}
        checkpoint()


def budget_stop(error):
    import budget
    if isinstance(error, budget.BudgetPaused):
        state = getattr(error, "state", "budget_paused")
        return RunStopped("budget_fault" if state == "fault" else state, str(error))
    return RunStopped("budget_fault", type(error).__name__)


def boundary():
    if active():
        import budget
        from aqi.core.llmcfg import creds
        try:
            config = creds()
            if not config:
                raise RunStopped("model_config", "model disabled or invalid")
            budget.preflight(config, allow_finish=purpose() == "finish")
        except budget.BudgetError as e:
            raise budget_stop(e) from e


def model_boundary(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        try:
            if active():
                kwargs["purpose"] = purpose()
            return fn(*args, **kwargs)
        except Exception as e:
            if active():
                import budget
                raise (budget_stop(e) if isinstance(e, budget.BudgetError)
                       else RunStopped("model_fault", type(e).__name__)) from e
            raise
    return wrapped


def finish_call(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not active():
            return fn(*args, **kwargs)
        try:
            previous = lifecycle_read()
            lifecycle_write("running", "", phase="finishing")
        except Exception as e:
            raise RunStopped("storage_fault", type(e).__name__) from e
        token = _FINISH.set(True)
        try:
            return fn(*args, **kwargs)
        finally:
            import sys
            stopping = sys.exc_info()[1]
            _FINISH.reset(token)
            try:
                lifecycle_write("running", "", phase=previous.get("phase", "planning"))
            except Exception as e:
                if stopping is None:
                    raise RunStopped("storage_fault", type(e).__name__) from e
                if isinstance(stopping, RunStopped):
                    stopping.lifecycle_error = type(e).__name__
    return wrapped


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
        directory = _os.open(_os.path.dirname(path) or ".", _os.O_RDONLY)
        try:
            _os.fsync(directory)
        finally:
            _os.close(directory)
    except Exception:
        try:
            _os.unlink(tmp)
        except OSError:
            pass
        raise
