"""QQ 侧可观测：延迟分位、回复率、近一小时活跃。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD, DATA
import json, time
from pathlib import Path

LAT = Path(DATA + "/qq_latency.jsonl")
BUS = Path(MUD + "/bus.jsonl")

def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * p))] if xs else 0

def main():
    now = time.time()
    lats = []
    if LAT.exists():
        for line in LAT.read_text(encoding="utf-8").splitlines():
            try: r = json.loads(line)
            except: continue
            if now - r.get("ts", 0) < 86400: lats.append(r.get("lat", 0))
    ins = outs = 0
    if BUS.exists():
        for line in BUS.read_text(encoding="utf-8").splitlines():
            try: r = json.loads(line)
            except: continue
            if r.get("source") == "qq" and now - r.get("ts", 0) < 3600:
                if r.get("kind") == "in": ins += 1
                elif r.get("kind") == "out": outs += 1
    print(f"回复样本(24h): {len(lats)} | p50 {pct(lats,0.5):.1f}s | p95 {pct(lats,0.95):.1f}s | max {max(lats) if lats else 0:.1f}s")
    print(f"近1小时: 收到 {ins} 条, 她说 {outs} 条 (比例 {outs/max(1,ins):.2f})")

if __name__ == "__main__":
    main()
