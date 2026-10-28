"""成长：先看清自己，再找师父；只在被攻击时自卫。
不主动挑事，不假设自己会什么。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime
from aqi.core.num import num

KEY = "progress"

def _load(): return runtime.load(KEY, {})
def _save(d): runtime.save(KEY, d)

def scan_due():
    d = _load()
    return time.time() - float(d.get("last_scan") or 0) > 3600

def mark_scan():
    d = _load(); d["last_scan"] = time.time(); _save(d)

def fighting(state):
    s = str(state.get("status_text") or "") + " " + str(state.get("status_words") or "")
    return any(k in s for k in ("战斗", "厮杀", "攻击", "搏斗", "受伤"))

def opportunities(state, world):
    out = []
    hp = state.get("hp_num") or {}
    drv = world.get("drives") or {}
    safe = num(hp, "water") > 100 and num(hp, "food") > 100
    if fighting(state):
        npcs = state.get("npcs") or []
        if npcs:
            out.append({"kind": "fight", "cmd": f"kill {npcs[0]}", "why": "被攻击了，先自卫", "need": "safety"})
        return out
    if safe and scan_due():
        out.append({"kind": "grow", "cmd": "score", "why": "看看自己现在什么水平", "need": "grow"})
        out.append({"kind": "grow", "cmd": "skills", "why": "看看会什么", "need": "grow"})
    # 找师父/学艺：只试没试过的话题
    if safe and (drv.get("胜任") or 0) < 0.6 and (state.get("npcs") or []):
        try:
            from aqi.social import npc_ask
            for n in (state.get("npcs") or [])[:1]:
                for t in ("拜师", "学艺"):
                    if t in (npc_ask.tried(str(n)) or []): continue
                    out.append({"kind": "ask", "cmd": f"ask {n} about {t}", "why": f"想学点本事，问{n}", "need": "grow"})
                    return out
        except Exception:
            pass
    return out
