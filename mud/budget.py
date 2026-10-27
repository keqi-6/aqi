"""每日花费：游戏侧（/tmp/token_usage.jsonl）+ 聊天侧（AstrBot provider_stats）。
价格按 DeepSeek 官方 CNY 价：空闲时减半；高峰=北京 9-12、14-18（工作日）。
"""
import json, os, sqlite3, sys
from datetime import datetime
from zoneinfo import ZoneInfo

LOG = "/tmp/token_usage.jsonl"
CHAT_DB = "/opt/astrbot/data/data_v4.db"
DSH_LOG = "/tmp/dsh_usage.jsonl"
CAP_YUAN = float(os.environ.get("DAILY_CAP_YUAN", "1.0"))
GAME_CAP = float(os.environ.get("GAME_CAP_YUAN", "0.95"))
TZ = ZoneInfo("Asia/Shanghai")

def is_peak(now=None):
    now = now or datetime.now(TZ)
    if now.weekday() >= 5:
        return False
    return (9 <= now.hour < 12) or (14 <= now.hour < 18)

def _day_range():
    now = datetime.now(TZ)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return start.timestamp(), (start.timestamp() + 86400)

def game_usage():
    if not os.path.exists(LOG): return {"in": 0, "out": 0, "hit": 0, "calls": 0}
    day = datetime.now(TZ).strftime("%m-%d")
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    for line in open(LOG, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if not r.get("t", "").startswith(day): continue
        a["in"] += r.get("in", 0); a["out"] += r.get("out", 0)
        a["hit"] += r.get("hit", 0); a["calls"] += 1
    return a

def chat_usage():
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    try:
        lo, hi = _day_range()
        c = sqlite3.connect(f"file:{CHAT_DB}?mode=ro", uri=True)
        for other, cached, out in c.execute(
                "select token_input_other, token_input_cached, token_output from provider_stats "
                "where start_time>=? and start_time<?", (lo, hi)):
            a["in"] += (other or 0) + (cached or 0)
            a["hit"] += (cached or 0)
            a["out"] += (out or 0)
            a["calls"] += 1
        c.close()
    except Exception:
        pass
    return a

def dsh_usage():
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    if not os.path.exists(DSH_LOG): return a
    day = datetime.now(TZ).strftime("%m-%d")
    for line in open(DSH_LOG, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if not str(r.get("t", "")).startswith(day): continue
        a["in"] += r.get("in", 0); a["hit"] += r.get("hit", 0); a["out"] += r.get("out", 0)
        a["calls"] += 1
    return a

def cost(a, peak=None):
    """人民币；deepseek-flash 价。命中/未命中/输出。"""
    peak = is_peak() if peak is None else peak
    p_hit = 0.04 if peak else 0.02
    p_miss = 2.0 if peak else 1.0
    p_out = 8.0 if peak else 4.0
    miss = max(0, a["in"] - a["hit"])
    return (a["hit"] * p_hit + miss * p_miss + a["out"] * p_out) / 1_000_000

def total():
    g, c, d = game_usage(), chat_usage(), dsh_usage()
    return g, c, d, cost(g) + cost(c) + cost(d)

def by_module(day_only=True):
    from collections import defaultdict
    day = datetime.now(TZ).strftime("%m-%d")
    out = defaultdict(lambda: {"in": 0, "out": 0, "hit": 0, "calls": 0})
    if not os.path.exists(LOG): return {}
    for line in open(LOG, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if day_only and not str(r.get("t", "")).startswith(day): continue
        m = r.get("mod", "?")
        out[m]["in"] += r.get("in", 0); out[m]["out"] += r.get("out", 0)
        out[m]["hit"] += r.get("hit", 0); out[m]["calls"] += 1
    return dict(out)

if __name__ == "__main__":
    g, c, d, spent = total()
    if "--modules" in sys.argv:
        for m, a in sorted(by_module().items(), key=lambda x: -cost(x[1])):
            print(f"{m:12s} {a['calls']:>4} 次 | 入 {a['in']:>7} 出 {a['out']:>6} | {cost(a):.4f} 元")
        sys.exit(0)
    if "--check" in sys.argv:
        sys.exit(1 if spent >= CAP_YUAN else 0)
    if "--check-game" in sys.argv:
        gc = cost(g)
        sys.exit(1 if gc >= GAME_CAP else 0)
    print(f"游戏预算：{cost(g):.3f}/{GAME_CAP:.2f} 元（单独封顶）")
    print(f"游戏：{g['calls']} 次 | 入 {g['in']} 出 {g['out']} 命中 {g['hit']} | {cost(g):.3f} 元")
    print(f"聊天：{c['calls']} 次 | 入 {c['in']} 出 {c['out']} 命中 {c['hit']} | {cost(c):.3f} 元")
    print(f"试点：{d['calls']} 次 | 入 {d['in']} 出 {d['out']} 命中 {d['hit']} | {cost(d):.3f} 元")
    print(f"合计 {spent:.3f} 元 ({'高峰' if is_peak() else '空闲'}) | 预算 {CAP_YUAN} 元 | 余 {CAP_YUAN - spent:.3f} 元")
