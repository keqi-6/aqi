"""jq 的经验价值：不是任务，是她学到"没头绪时看一眼有线索"。
- 每次 jq 给出可执行线索 → 记一次有效
- 按线索做完/拿到东西 → 记一次兑现，权重更高
- 这些只影响她选不选 jq，不生成意图
"""
import sys, time
from aqi.core import runtime

KEY = "jq_exp"

def load():
    return runtime.load(KEY, {"checks": 0, "hints": 0, "done": 0, "rewards": 0, "ts": 0})

def save(d):
    runtime.save(KEY, d)

@runtime.atomic_state
def on_jq(has_hint):
    d = load(); d["checks"] = int(d.get("checks", 0)) + 1
    if has_hint: d["hints"] = int(d.get("hints", 0)) + 1
    d["ts"] = runtime.state_time(time.time()); save(d)

@runtime.atomic_state
def on_done():
    d = load(); d["done"] = int(d.get("done", 0)) + 1; d["ts"] = runtime.state_time(time.time()); save(d)

@runtime.atomic_state
def on_reward():
    d = load(); d["rewards"] = int(d.get("rewards", 0)) + 1; d["ts"] = runtime.state_time(time.time()); save(d)

def value(idle=True):
    """没头绪时，jq 值多少。兑现过越高；从没兑现过也不会为 0（至少给线索）。"""
    d = load()
    v = 0.25
    v += min(0.45, 0.15 * int(d.get("done", 0)))
    v += min(0.2, 0.1 * int(d.get("rewards", 0)))
    if int(d.get("hints", 0)) >= 1: v += 0.15
    return round(min(0.9, v), 2) if idle else round(min(0.4, v * 0.5), 2)

def note():
    d = load()
    if int(d.get("done", 0)) > 0:
        return "经验：按 jq 的提示做，通常能拿到线索或东西；没头绪时先看 jq"
    if int(d.get("hints", 0)) > 0:
        return "经验：jq 一般会给一条能做的线索"
    return ""
