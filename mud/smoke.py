"""能力冒烟：检查"该在工作的东西还在工作"，坏了立刻发现。
输出 JSON 报告；退出码 1 = 有红灯。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD, DATA, rt
import json, os, sys, time

def _age_h(path):
    try: return (time.time() - os.path.getmtime(path)) / 3600
    except FileNotFoundError: return 999

def _lines(path):
    try: return sum(1 for _ in open(path, encoding="utf-8"))
    except FileNotFoundError: return 0

def check():
    # 运行态文件一律走 rt()：它尊重 AQI_RUNTIME。曾经这里用 MUD + "/" 硬拼，
    # 于是隔离环境/新实例下冒烟读的仍是生产数据（02 §4 禁止测试碰生产）。
    r = {}
    try:
        from aqi.core import store as _S
        _sk = sum(_S.stats().get("skills", {}).values())
    except Exception:
        _sk = 0
    r["技能库"] = {"ok": _sk > 0, "detail": f"store.skills {_sk} 条"}
    try:
        m = json.load(open(rt("map.json"), encoding="utf-8"))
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
    r["人格状态"] = {"ok": _age_h(rt("state.json")) < 6, "detail": f"{_age_h(rt('state.json')):.1f}h 前反思"}
    r["游戏状态"] = {"ok": _age_h(rt("world.json")) < 2, "detail": f"{_age_h(rt('world.json')):.1f}h 前活动"}
    try:
        from aqi.body import capture
        segs = capture.segments()
        r["会话捕获"] = {"ok": len(segs) > 0, "detail": f"最近 {len(segs)} 段"}
    except Exception as e:
        r["会话捕获"] = {"ok": False, "detail": str(e)}
    # 情绪/自省
    r["情绪"] = {"ok": os.path.exists(rt("affect.json")), "detail": "有" if os.path.exists(rt("affect.json")) else "缺失"}
    import glob
    _bk = sorted(glob.glob(DATA + "/backup/store-*.jsonl"))
    _age = _age_h(_bk[-1]) if _bk else 999
    r["备份"] = {"ok": _age < 48, "detail": f"{len(_bk)} 份，最新 {_age:.1f}h 前" if _bk else "无备份"}
    r["自我本子"] = {"ok": _lines(rt("self.md")) >= 3, "detail": f"{_lines(rt('self.md'))} 行"}
    r["服务声明"] = _service_declarations()
    return r


def _service_declarations():
    """svc.py 在册的服务，启动脚本必须真的存在、且不能被默认关掉。

    为什么查这个：pilot 曾经登记在 svc.SERVICES 里，但 pilot_loop.sh 第 4 行
    `if [ "${AQI_ENABLE_PILOT:-0}" != "1" ]; then exit 0` —— 全库没有任何地方把
    它设为 1。于是这个服务永远空转，而在册本身让人觉得"它在跑"。
    这就是 01 §8 说的静默偏移，只能靠静态核对发现，进程表看不出来。

    路径直接取 svc.SERVICES 求值后的结果，不用正则去猜 `MUD + "/x.sh"`。
    """
    import re, shlex
    try:
        sys.path.insert(0, MUD)
        from svc import SERVICES
    except Exception as e:
        return {"ok": False, "detail": f"读不到 svc.SERVICES: {type(e).__name__}: {e}"}
    missing, always_off = [], []
    for name, argv in SERVICES.items():
        for arg in argv:
            if not isinstance(arg, str) or not os.path.isabs(arg):
                continue
            base = os.path.basename(arg)
            if not (base.endswith(".py") or base.endswith(".sh")):
                continue
            if not os.path.exists(arg):
                missing.append(f"{name}->{base}")
                continue
            if not arg.endswith(".sh"):
                continue
            try:
                body = open(arg, encoding="utf-8").read()
            except OSError:
                continue
            for var, default in re.findall(r'\$\{(AQI_\w+):-(\w+)\}', body):
                if default != "0":
                    continue
                # 全库是否有人把它设成 1
                enabled = False
                for root, dirs, files in os.walk(os.path.dirname(MUD)):
                    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "emb", "data")]
                    for f in files:
                        if not f.endswith((".py", ".sh", ".json", ".yml")):
                            continue
                        full = os.path.join(root, f)
                        try:
                            if re.search(var + r'=1\b', open(full, encoding="utf-8").read()):
                                enabled = True
                                break
                        except Exception:
                            continue
                    if enabled:
                        break
                if not enabled:
                    always_off.append(f"{name}:{var} 默认0且全库无处启用")
    problems = missing + always_off
    return {"ok": not problems,
            "detail": f"{len(SERVICES)} 个服务" if not problems else "; ".join(problems)}


if __name__ == "__main__":
    r = check()
    bad = [k for k, v in r.items() if not v["ok"]]
    for k, v in r.items():
        print(("✅" if v["ok"] else "❌"), k, "—", v["detail"])
    print("红灯:", bad if bad else "无")
    sys.exit(1 if bad else 0)
