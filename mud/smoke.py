"""能力冒烟：检查"该在工作的东西还在工作"，坏了立刻发现。
输出 JSON 报告；退出码 1 = 有红灯。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD, DATA
import json, os, sys, time

def _age_h(path):
    try: return (time.time() - os.path.getmtime(path)) / 3600
    except FileNotFoundError: return 999

def _lines(path):
    try: return sum(1 for _ in open(path, encoding="utf-8"))
    except FileNotFoundError: return 0

def check():
    base = MUD + "/"
    r = {}
    try:
        from aqi.core import store as _S
        _sk = sum(_S.stats().get("skills", {}).values())
    except Exception:
        _sk = 0
    r["技能库"] = {"ok": _sk > 0, "detail": f"store.skills {_sk} 条"}
    try:
        m = json.load(open(base+"map.json", encoding="utf-8"))
        r["世界地图"] = {"ok": len(m.get("rooms", {})) >= 3, "detail": f"{len(m.get('rooms',{}))} 个房间"}
    except Exception as e:
        r["世界地图"] = {"ok": False, "detail": str(e)}
    try:
        from aqi.core import store as _S
        _st = _S.stats()
        _facts = sum(_st.get("facts", {}).values()); _ev = sum(_st.get("events", {}).values())
        r["知识库"] = {"ok": _facts > 10, "detail": f"store.facts {_facts} 条"}
        r["记忆库"] = {"ok": _ev > 10, "detail": f"store.events {_ev} 条"}
    except Exception as e:
        r["知识库"] = {"ok": False, "detail": str(e)}; r["记忆库"] = {"ok": False, "detail": str(e)}
    r["人格状态"] = {"ok": _age_h(base+"state.json") < 6, "detail": f"{_age_h(base+'state.json'):.1f}h 前反思"}
    r["游戏状态"] = {"ok": _age_h(base+"world.json") < 2, "detail": f"{_age_h(base+'world.json'):.1f}h 前活动"}
    try:
        from aqi.body import capture
        segs = capture.segments()
        r["会话捕获"] = {"ok": len(segs) > 0, "detail": f"最近 {len(segs)} 段"}
    except Exception as e:
        r["会话捕获"] = {"ok": False, "detail": str(e)}
    # 情绪/自省
    r["情绪"] = {"ok": os.path.exists(base+"affect.json"), "detail": "有" if os.path.exists(base+"affect.json") else "缺失"}
    import glob
    _bk = sorted(glob.glob(DATA + "/backup/store-*.jsonl"))
    _age = _age_h(_bk[-1]) if _bk else 999
    r["备份"] = {"ok": _age < 48, "detail": f"{len(_bk)} 份，最新 {_age:.1f}h 前" if _bk else "无备份"}
    r["自我本子"] = {"ok": _lines(base+"self.md") >= 3, "detail": f"{_lines(base+'self.md')} 行"}
    return r

if __name__ == "__main__":
    r = check()
    bad = [k for k, v in r.items() if not v["ok"]]
    for k, v in r.items():
        print(("✅" if v["ok"] else "❌"), k, "—", v["detail"])
    print("红灯:", bad if bad else "无")
    sys.exit(1 if bad else 0)
