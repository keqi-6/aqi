"""每日 token 预算：按 DeepSeek 官方价格估算花费。
高峰：北京时间周一至周五 9-12、14-18；其余（含周末）为空闲，价格减半。
deepseek-flash：输入命中 0.02/0.04，未命中 1/2，输出 4/8（元/百万 tokens）
"""
import json, os, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo

LOG = "/tmp/token_usage.jsonl"
CAP_YUAN = float(os.environ.get("DAILY_CAP_YUAN", "1.0"))

def is_peak(now=None):
    now = now or datetime.now(ZoneInfo("Asia/Shanghai"))
    if now.weekday() >= 5:
        return False
    h = now.hour
    return (9 <= h < 12) or (14 <= h < 18)

def today_usage():
    if not os.path.exists(LOG): return {"in": 0, "out": 0, "hit": 0, "calls": 0}
    day = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%m-%d")
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    for line in open(LOG, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if not r.get("t", "").startswith(day): continue
        a["in"] += r.get("in", 0); a["out"] += r.get("out", 0)
        a["hit"] += r.get("hit", 0); a["calls"] += 1
    return a

def cost(a, peak=None):
    peak = is_peak() if peak is None else peak
    p_in_hit = 0.04 if peak else 0.02
    p_in_miss = 2.0 if peak else 1.0
    p_out = 8.0 if peak else 4.0
    miss = max(0, a["in"] - a["hit"])
    return (a["hit"] * p_in_hit + miss * p_in_miss + a["out"] * p_out) / 1_000_000

if __name__ == "__main__":
    a = today_usage(); c = cost(a)
    if "--check" in sys.argv:
        # 退出码 1 = 超预算，daemon 据此跳过这一轮
        sys.exit(1 if c >= CAP_YUAN else 0)
    print(f"今日 {a['calls']} 次调用 | 输入 {a['in']} 输出 {a['out']} 命中 {a['hit']}")
    print(f"估算花费 {c:.3f} 元 ({'高峰' if is_peak() else '空闲'}) | 预算 {CAP_YUAN} 元 | 余 {CAP_YUAN - c:.3f} 元")
