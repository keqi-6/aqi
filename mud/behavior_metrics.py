"""行为评估：不靠感觉，给几个"像人"的指标。
用法：python3 behavior_metrics.py [--json]
"""
import sys, json, collections
sys.path.insert(0, "/opt/qqbot/mud")
try:
    from aqi.core.paths import MUD as _MUD, rt as _rt
except Exception:
    _MUD = "/opt/qqbot/mud"
    def _rt(name): return _MUD + "/" + name

def _rows(n=500):
    try:
        return [json.loads(l) for l in open(_rt("bus.jsonl"), encoding="utf-8")][-n:]
    except Exception:
        return []

def compute():
    from aqi.core import runtime
    w = runtime.load("world", {})
    log = w.get("log") or []
    asks = [str(e.get("task") or "") for e in log if "ask " in str(e.get("task") or "").lower()]
    repeats = collections.Counter(a.split("→")[0].strip() for a in asks)
    intents = runtime.load("intentions", [])
    gaps = runtime.load("info_gaps", {})
    seqs = runtime.load("behavior_seqs", {})
    try:
        from aqi.world import map as _wmap
        rooms = (_wmap.load().get("rooms") or {})
    except Exception:
        rooms = {}
    revives = [r for r in _rows(2000) if r.get("kind") == "revive"]
    buys = [str(e.get("task") or "") for e in log if "buy " in str(e.get("task") or "").lower()]
    try:
        from aqi.mind import interview as _iv
        _snap = _iv.snapshot()
        _age = _snap.get("selfstate_age_s")
        _recent_n = len(_snap.get("recent_game") or [])
    except Exception:
        _age, _recent_n = None, 0
    return {
        "最近动作数": len(log),
        "重复最多的一句": (repeats.most_common(1)[0] if repeats else ("", 0)),
        "意图_活跃": len([i for i in intents if i.get("status") == "active"]),
        "意图_完成": len([i for i in intents if i.get("status") == "done"]),
        "意图_放弃": len([i for i in intents if i.get("status") == "abandoned"]),
        "信息缺口": len([g for g in gaps.values() if not g.get("known") and not g.get("closed")]),
        "行为序列": len(seqs),
        "已知房间": len(rooms),
        "死亡/复活记录": len(revives),
        "购买次数": len(buys),
        "selfstate年龄s": _age,
        "最近游戏事实数": _recent_n,
    }

def report():
    m = compute()
    return "\n".join(f"- {k}: {v}" for k, v in m.items())

if __name__ == "__main__":
    m = compute()
    print(json.dumps(m, ensure_ascii=False, indent=1) if "--json" in sys.argv else report())
