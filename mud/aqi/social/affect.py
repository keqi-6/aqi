"""情绪：Panksepp 式的基本情绪系统 + 旧的效价/唤醒（兼容）。
每种情绪有自己的半衰期；说话语气由当下最强的那种决定。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import time
from aqi.core import runtime

from aqi.core.paths import rt
PATH = rt("affect.json")
BASE = {"valence": 0.0, "arousal": 0.3}          # 兼容旧字段
SYS = {"seeking": 0.35, "play": 0.2, "care": 0.2, "panic": 0.1, "fear": 0.1, "rage": 0.0}
HALF = {"seeking": 30, "play": 20, "care": 120, "panic": 60, "fear": 20, "rage": 30}  # 分钟
NAME = {"seeking": "想探索", "play": "想玩", "care": "想关心", "panic": "失落", "fear": "发怵", "rage": "来气"}

def _now():
    return runtime.state_time(time.time())

def _load():
    d = runtime.load("affect", {})
    # AQI-LIFE-20261102：旧字段也须读回，否则连续更新和重启都会复位。
    out = {k: float(d.get(k, v)) for k, v in {**BASE, **SYS}.items()}
    out["ts"] = d.get("ts", _now())
    out["why"] = d.get("why", "")
    return out

def _save(d):
    d["ts"] = _now()
    runtime.save("affect", d)

def current():
    d = _load()
    age = max(0.0, (_now() - d["ts"]) / 60.0)
    out = {"valence": round(d["valence"], 2), "arousal": round(d["arousal"], 2),
           "why": d.get("why", "")}
    for k in SYS:
        out[k] = round(d.get(k, SYS[k]) * (0.5 ** (age / HALF[k])), 2)
    return out

@runtime.atomic_state
def apply(dv=0.0, da=0.0, why=""):
    """兼容旧接口：只动效价/唤醒。"""
    d = current()
    d["valence"] = max(-1.0, min(1.0, d["valence"] + dv))
    d["arousal"] = max(0.0, min(1.0, d["arousal"] + da))
    if why: d["why"] = why[:40]
    _save(d)
    return d

@runtime.atomic_state
def feel(system, delta, why=""):
    """给某种基本情绪一个冲量。"""
    d = current()
    if system not in SYS: return d
    d[system] = max(0.0, min(1.0, d[system] + delta))
    if why: d["why"] = why[:40]
    _save(d)
    return d

def dominant():
    d = current()
    best = max(SYS, key=lambda k: d.get(k, 0))
    return best, d[best]


def action_ops(pre, post, ok):
    """原affect_react的身体变化计算；无状态读取，恢复时可复用。"""
    from aqi.core.num import num
    def delta(k):
        try:
            return (post.get(k) or 0) - (pre.get(k) or 0)
        except Exception:
            return 0
    changes = []
    if delta("food") >= 5:
        changes.append((0.08, 0.03, "吃饱了些"))
    if delta("water") >= 5:
        changes.append((0.08, 0.03, "解了渴"))
    if not ok:
        changes.append((-0.03, 0.0, "没做成"))
    if num(post, "food") < 10 or num(post, "water") < 10:
        changes.append((-0.04, 0.02, "又渴又饿"))
    return [{"op": "affect", "args": {"dv": dv, "da": da, "why": why}}
            for dv, da, why in changes]

def tone():
    d = current(); k, v = dominant()
    if v < 0.35:
        return "平平的，没什么起伏"
    extra = {
        "seeking": "心里痒，想去看看没去过的地方",
        "play": "想逗两句，放松",
        "care": "有点惦记人，想问一句",
        "panic": "空落落的，不太想说话",
        "fear": "有点发怵，想先稳住",
        "rage": "不太痛快，话会短",
    }[k]
    return NAME[k] + "：" + extra

if __name__ == "__main__":
    print("现在:", current()); print("主情绪:", dominant()); print("语气:", tone())
