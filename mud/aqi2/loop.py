"""P1.4 最小自主回合：observe → decide → act → judge → learn。

TEST ONLY（P3-E）：生产无调用者；生产循环是 brain.main via cli_brain。
保留仅用于测试/实验，不要接回 daemon。

身体仍然是 `aqi2/cli_service.py`（唯一 MUD 连接）；本进程只通过 Unix socket
发命令，不自己登录。默认 dry-run：只观察/决策，不执行动作。
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aqi.core import runtime
from aqi.mind import mind, drives
from aqi2 import persist, learn, context, stagnation
from aqi2 import ask as ask_protocol
from aqi2.result import judge
from aqi2.cli import send as cli_send

OBSERVE = ("look", "hp", "i", "jq")
DIRS = {"north", "south", "east", "west", "northeast", "northwest",
        "southeast", "southwest", "up", "down", "n", "s", "e", "w",
        "ne", "nw", "se", "sw", "u", "d"}
MAX_CMDS = 3
SOCK = os.environ.get("AQI2_CLI_SOCK", "/tmp/aqi2_cli.sock")


class Guard:
    """live 前的门禁：预算、运行时长、连续失败、身体 socket。"""

    def __init__(self, live=False, max_runtime=1800, max_failures=3):
        self.live = live
        self.start = time.time()
        self.max_runtime = float(max_runtime)
        self.max_failures = int(max_failures)
        self.failures = 0

    def budget(self):
        try:
            import budget as _b
            g, c, d, spent = _b.total()
            return {"game": round(_b.cost(g), 3), "total": round(spent, 3),
                    "game_cap": _b.GAME_CAP, "total_cap": _b.CAP_YUAN}
        except Exception as e:
            return {"error": f"{type(e).__name__}: {e}"}

    def note_result(self, executed):
        """连续 known 失败计数；有成功/未知就清零。"""
        for r in (executed or []):
            if r.get("known") and not r.get("ok"):
                self.failures += 1
            elif r.get("known") and r.get("ok"):
                self.failures = 0
        return self.failures

    def stop_reason(self, live=None):
        live = self.live if live is None else live
        if not os.path.exists(SOCK):
            return "cli_socket_missing"
        if time.time() - self.start > self.max_runtime:
            return "max_runtime"
        if self.failures >= self.max_failures:
            return "max_failures"
        if live:
            b = self.budget()
            if b.get("error"):
                return "budget_unverifiable"
            if b.get("game", 0) >= b.get("game_cap", 0) or b.get("total", 0) >= b.get("total_cap", 0):
                return "budget"
        return ""


def _head(cmd):
    return str(cmd or "").strip().split()[0].lower() if str(cmd or "").strip() else ""


def observe(send=cli_send):
    """只跑只读观察命令；失败就停止本轮，避免拿旧状态决策。"""
    out = []
    for cmd in OBSERVE:
        try:
            r = send(cmd, timeout=20) if _accepts_timeout(send) else send(cmd)
        except Exception as e:
            out.append({"cmd": cmd, "ok": False, "error": f"{type(e).__name__}: {e}"})
            if cmd in ("look", "hp"):
                raise RuntimeError(f"观察失败：{cmd}: {e}")
            continue
        out.append({"cmd": cmd, "ok": not (r or {}).get("error"),
                    "error": (r or {}).get("error", ""),
                    "parsed_status": ((r or {}).get("action") or {}).get("known")})
        if cmd in ("look", "hp") and (r or {}).get("error"):
            raise RuntimeError(f"观察失败：{cmd}: {r.get('error')}")
    return out


def _accepts_timeout(fn):
    try:
        import inspect
        return "timeout" in inspect.signature(fn).parameters
    except Exception:
        return False


def current():
    return persist.current()


def one_tick(dry_run=True, send=cli_send, max_steps=MAX_CMDS):
    """跑一回合。返回可 JSON 化的摘要。"""
    obs = observe(send)
    world = runtime.load("world", {}) or {}
    state = world.get("last_state") or {}
    if not state.get("location") and not state.get("hp_num"):
        return {"ok": False, "error": "没有可用观测", "observe": obs}
    # 停滞：只提醒/停，不强制换方向
    try:
        sg = stagnation.note(world, state)
        _persist_world(world, ("progress_ledger", "stagnation_warnings", "stagnation_notice"))
        if sg.get("stop"):
            return {"ok": False, "stopped": "stagnation", "stagnation": sg, "observe": obs}
    except Exception:
        sg = {}
    try:
        drv = drives.compute(state, world)
    except Exception as e:
        drv = {}
    world["drives"] = drv
    try:
        memory = context.build(state, world)
    except Exception:
        memory = ""
    try:
        d = mind.decide(state, world, drv, memory=memory)
    except Exception as e:
        return {"ok": False, "error": f"decide: {type(e).__name__}: {e}", "observe": obs}

    decision = {"think": d.get("think", ""), "action": d.get("action", "idle"),
                "plan": list(d.get("plan") or ([d.get("cmd")] if d.get("cmd") else [])),
                "text": d.get("text", "")}
    if dry_run:
        return {"ok": True, "dry_run": True, "observe": obs, "decision": decision}

    action = str(decision["action"] or "idle")
    if action == "idle":
        return {"ok": True, "dry_run": False, "decision": decision, "executed": []}
    if action == "say":
        text = str(decision.get("text") or "").strip()
        if not text:
            return {"ok": False, "error": "say 没有文本", "decision": decision}
        r = _send(send, "say " + text[:80])
        return {"ok": True, "decision": decision,
                "executed": [{"cmd": "say", "ok": not (r or {}).get("error")}]}

    executed = []
    for cmd in decision["plan"][:max(1, int(max_steps))]:
        cmd = str(cmd).strip()
        if not cmd:
            continue
        if _head(cmd) == "ask":
            try:
                w2 = runtime.load("world", {}) or {}
                st2 = w2.get("last_state") or state
                ar = ask_protocol.run(cmd, st2, w2, send, sleep=time.sleep)
                _persist_world(w2, ("npc_topics", "npc_ask_attempts", "ask_last_at"))
            except Exception as e:
                ar = {"status": "error", "cmd": cmd, "error": f"{type(e).__name__}: {e}"}
            executed.append({"cmd": cmd, "ok": ar.get("status", "") in
                             ("all_list", "valid_info", "valid_negative", "valid_trivial"),
                             "known": ar.get("status") != "unknown",
                             "status": ar.get("status"), "answer": ar.get("answer", "")[:200]})
            if ar.get("status") == "absent":
                break
            continue
        before = current()
        r = _send(send, cmd)
        raw = str((r or {}).get("raw") or "")
        after = current()
        if _head(cmd) in DIRS or _head(cmd) == "climb":
            # 移动后补 look，才可能知道到了哪；否则 unknown 不记成败
            _send(send, "look")
            after = current()
        res = judge(cmd, before, after, raw)
        if _head(cmd) in DIRS or _head(cmd) == "climb":
            try:
                learn.record_action(res, raw)
            except Exception:
                pass
        executed.append({"cmd": cmd, "ok": res.ok, "known": res.known,
                         "error": res.error, "changes": res.changes})
        if res.known and not res.ok:
            break
    return {"ok": True, "dry_run": False, "decision": decision, "executed": executed}


def _persist_world(world, keys):
    """只合并 loop 自己产生的键，避免覆盖 CLI 服务刚写的最新观测。"""
    try:
        def fn(cur):
            cur = cur or {}
            for k in keys:
                if k in (world or {}):
                    cur[k] = world[k]
            return cur
        runtime.update("world", fn)
    except Exception:
        pass


def _send(send, cmd):
    try:
        return send(cmd, timeout=20) if _accepts_timeout(send) else send(cmd)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "raw": ""}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="真正执行决策；默认 dry-run")
    ap.add_argument("--dry-run", action="store_true", help="只观察/决策，不执行（默认行为）")
    ap.add_argument("--steps", type=int, default=1, help="回合数（默认 1）")
    ap.add_argument("--interval", type=float, default=600, help="回合间隔秒（默认 600）")
    ap.add_argument("--max-steps", type=int, default=MAX_CMDS)
    ap.add_argument("--max-runtime", type=float, default=1800)
    ap.add_argument("--max-failures", type=int, default=3)
    args = ap.parse_args()
    if args.live and args.dry_run:
        ap.error("--live 与 --dry-run 不能同时用")
    live = bool(args.live)
    guard = Guard(live=live, max_runtime=args.max_runtime, max_failures=args.max_failures)
    # live 前先查预算：超了就一条命令都不发
    if live:
        b = guard.budget()
        print(json.dumps({"preflight": "budget", "live": True, **b}, ensure_ascii=False, indent=1))
        if b.get("error") or b.get("game", 0) >= b.get("game_cap", 0) or b.get("total", 0) >= b.get("total_cap", 0):
            print(json.dumps({"ok": False, "stopped": "budget" if not b.get("error") else "budget_unverifiable",
                              "budget": b}, ensure_ascii=False, indent=1))
            return 2
    for i in range(max(1, int(args.steps))):
        reason = guard.stop_reason(live=live)
        if reason:
            print(json.dumps({"ok": False, "stopped": reason, "tick": i,
                              "budget": guard.budget()}, ensure_ascii=False, indent=1))
            return 2
        try:
            out = one_tick(dry_run=(not live), max_steps=args.max_steps)
        except Exception as e:
            out = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        out["tick"] = i
        out["budget"] = guard.budget()
        print(json.dumps(out, ensure_ascii=False, indent=1))
        guard.note_result(out.get("executed") or [])
        if not live:
            break
        if i < max(1, int(args.steps)) - 1:
            time.sleep(max(1.0, float(args.interval)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
