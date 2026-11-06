"""P3 入口：现有 brain.main + CLI Body adapter。

不新写 loop；决策/动作/judge/学习仍由 aqi.game.turn / brain 负责。
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aqi.core import driver, presence
from aqi.core.paths import resource, MUD, INSTANCE
import brain
from aqi2.cli_body import CLIBody

_BUDGET_LOG = resource("AQI_BUDGET_LOG", "budget_rounds.jsonl", os.path.join(MUD, "budget_rounds.jsonl"))


def _snapshot():
    try:
        import budget
        g, c, d, spent = budget.total()
        return {"total": round(spent, 6), "game": round(budget.game_cost(), 6)}
    except Exception:
        return {}


def _record_batch(before, after, steps, rc):
    try:
        import json, time
        b, a = before or {}, after or {}
        row = {"ts": time.time(), "steps": int(steps), "rc": int(rc) if rc is not None else 0,
               "before": b, "after": a,
               "delta_total": round(float(a.get("total", 0)) - float(b.get("total", 0)), 6),
               "delta_game": round(float(a.get("game", 0)) - float(b.get("game", 0)), 6)}
        with open(_BUDGET_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _service_ok():
    """单身体 preflight：必须真的回房间，空 raw/半截 raw 不算可用。"""
    try:
        from aqi2 import cli
        r = cli.alive(timeout=8)
        if not r.get("ok"):
            print("service_unavailable_reason:", r.get("reason"))
            return False
        return True
    except Exception:
        return False


def _budget_ok():
    """批处理前的预算门禁；新实例账本/价格不可读时闭锁。

    口径：game_cost() 按每次调用的时刻计价；不能用 cost(聚合量)——那会随「现在
    是否高峰」把全天重定价（09:00 翻倍误伤，10-30 现场）。
    """
    try:
        import budget
        if INSTANCE:
            from aqi.core.llmcfg import creds
            budget.preflight(creds())
            return True
        g, c, d, spent = budget.total()
        gc = budget.game_cost()
        if gc >= budget.GAME_CAP:
            print(f"budget_blocked: game={gc:.3f}/{budget.GAME_CAP} total={spent:.3f}")
            return False
    except Exception as e:
        if INSTANCE:
            print("budget_unavailable:", type(e).__name__, str(e))
            return False
    return True


def _run_instance(steps, resume):
    from aqi2 import cli
    from aqi.core.llmcfg import creds
    import budget
    lease = driver.acquire()
    if lease is None:
        print("driver_busy: 已有驱动者在跑")
        return 2
    os.environ["AQI_DRIVER_TOKEN"] = lease.token
    terminal = {"state": "failed", "reason": "storage_fault", "saved": False}
    phase, rc = "storage_fault", 4
    try:
        previous = presence.lifecycle_read()
        if previous["state"] in ("paused", "failed", "running") and not resume:
            terminal = dict(previous)
            if terminal["state"] == "running":
                terminal.update(state="paused", reason="interrupted", saved=False)
            print("resume_required:", terminal["reason"])
            rc = 4 if terminal["state"] == "failed" else 3
        else:
            config = creds()
            if not config:
                raise presence.RunStopped("model_config", "model disabled or invalid")
            try:
                budget.preflight(config)
            except budget.BudgetError as e:
                raise presence.budget_stop(e) from e
            presence.lifecycle_write("running", "", phase="planning", saved=False)
            phase = "service_fault"
            response = cli.control("resume", token=lease.token)
            if response.get("error"):
                raise presence.RunStopped(response.get("stop_reason", "service_fault"))
            phase = "brain_fault"
            brain.BODY = CLIBody()
            brain.main(int(steps))
            terminal = {"state": "completed", "reason": "batch_complete", "saved": True}
            rc = 0
    except presence.RunStopped as e:
        paused = e.reason in ("budget_paused", "wind_down", "interrupted", "call_limit")
        terminal = {"state": "paused" if paused else "failed", "reason": e.reason,
                    "detail": e.detail, "saved": e.saved}
        for key in ("save_error", "lifecycle_error"):
            if getattr(e, key, None):
                terminal[key] = getattr(e, key)
        rc = 3 if paused else 4
        if terminal.get("save_error") or terminal.get("lifecycle_error"):
            rc = 4
    except KeyboardInterrupt:
        terminal = {"state": "paused", "reason": "interrupted", "saved": False}
        rc = 130
    except Exception as e:
        terminal = {"state": "failed", "reason": phase,
                    "detail": type(e).__name__, "saved": False}
    finally:
        # Fence ordinary commands first. A failed save must never skip disconnect.
        terminal.pop("ts", None)
        terminal.pop("phase", None)
        try:
            presence.lifecycle_write(**terminal)
        except Exception as e:
            terminal["lifecycle_error"] = type(e).__name__
            rc = 4
        try:
            response = cli.control("pause", token=lease.token)
            terminal["cleanup"] = response.get("cleanup") or {
                "socket_closed": False, "error": response.get("error", "missing_ack")}
        except Exception as e:
            terminal["cleanup"] = {"socket_closed": False, "error": type(e).__name__}
        if not terminal["cleanup"].get("socket_closed"):
            rc = 4
        try:
            presence.lifecycle_write(**terminal)
        except Exception as e:
            print("lifecycle_save_failed:", type(e).__name__)
            rc = 4
        os.environ.pop("AQI_DRIVER_TOKEN", None)
        lease.release()
    print("lifecycle:", terminal["state"], terminal["reason"],
          "saved=", terminal.get("saved", False), "cleanup=", terminal.get("cleanup"))
    return rc


def run(steps=1, resume=False):
    if INSTANCE:
        return _run_instance(steps, resume)
    if not _budget_ok():
        return 3
    lease = driver.acquire()
    if lease is None:
        print("driver_busy: 已有驱动者在跑")
        return 2
    # 写命令必须携带本租约 token；启动/无租约窗口里 service 拒写。
    os.environ["AQI_DRIVER_TOKEN"] = lease.token
    try:
        if not _service_ok():
            print("service_unavailable: CLI 身体不可用，不启动 brain")
            return 4
        before = _snapshot()
        brain.BODY = CLIBody()
        rc = brain.main(int(steps))
        _record_batch(before, _snapshot(), steps, rc)
        return rc
    finally:
        os.environ.pop("AQI_DRIVER_TOKEN", None)
        lease.release()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=1)
    ap.add_argument("--resume", action="store_true", help="显式恢复暂停；仍重新检查费用与配置")
    args = ap.parse_args()
    return run(args.steps, resume=args.resume)


if __name__ == "__main__":
    raise SystemExit(main())
