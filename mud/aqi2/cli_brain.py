"""P3 入口：现有 brain.main + CLI Body adapter。

不新写 loop；决策/动作/judge/学习仍由 aqi.game.turn / brain 负责。
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aqi.core import driver
import brain
from aqi2.cli_body import CLIBody

_BUDGET_LOG = os.environ.get("AQI_BUDGET_LOG",
                             os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                          "budget_rounds.jsonl"))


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
    """批处理前的预算门禁；预算不可读时放行，读得到就严格。

    口径：game_cost() 按每次调用的时刻计价；不能用 cost(聚合量)——那会随「现在
    是否高峰」把全天重定价（09:00 翻倍误伤，10-30 现场）。
    """
    try:
        import budget
        g, c, d, spent = budget.total()
        gc = budget.game_cost()
        if gc >= budget.GAME_CAP:
            print(f"budget_blocked: game={gc:.3f}/{budget.GAME_CAP} total={spent:.3f}")
            return False
    except Exception:
        pass
    return True


def run(steps=1):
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
    args = ap.parse_args()
    return run(args.steps)


if __name__ == "__main__":
    raise SystemExit(main())
