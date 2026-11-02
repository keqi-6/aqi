"""每日花费：游戏侧（/tmp/token_usage.jsonl）+ 聊天侧（AstrBot provider_stats）。

**计价口径：每条调用按它发生的那一刻的价格结算（M1）。**
价格按 DeepSeek 官方 CNY 价：空闲时减半；高峰=北京 9-12、14-18（工作日）。
历史教训：先聚合成「今天一共多少 token」再用 `is_peak()`（当前时刻）定价，
09:00 一进高峰，同一批 token 的钱会翻倍（0.536 → 1.073），身体被误判超预算冻结；
18:00 出高峰又减半复活。`cost()` 只留给「看某一刻的聚合快照」展示用，门禁一律用
`game_cost()/total()`（按次计价）。
参考：litellm@369f3cb litellm/cost_calculator.py:414/1580（一次调用结算一次）；
      prometheus/client_python@ff9a2d3 prometheus_client/metrics.py:299-356（周期内只增不减）。
"""
import json, os, sqlite3, sys
from datetime import datetime
from zoneinfo import ZoneInfo

LOG = "/tmp/token_usage.jsonl"
CHAT_DB = "/opt/astrbot/data/data_v4.db"
DSH_LOG = "/tmp/dsh_usage.jsonl"
CAP_YUAN = float(os.environ.get("DAILY_CAP_YUAN", "1.0"))
# 没有 side 字段的旧日志按模块名归类（安全网）：这些是 QQ 侧调用，记 chat。
CHAT_MODULES = {"memory_judge_chat", "chat_summary", "group_style", "group_memory",
                "reconcile", "humanize", "self_note", "world_guard"}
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

def _parse_t(t, now=None):
    """日志里的 '%m-%d %H:%M' → 带时区的 datetime；解析不了就退回 now。"""
    now = now or datetime.now(TZ)
    try:
        mm, dd = str(t)[:5].split("-")
        hh, mi = str(t)[6:11].split(":")
        return datetime(now.year, int(mm), int(dd), int(hh), int(mi), tzinfo=TZ)
    except Exception:
        return now

def _side(row):
    """这一行该记哪份预算：显式 side 优先；旧行按模块名兜底。"""
    s = str((row or {}).get("side") or "").strip()
    if s in ("game", "chat"):
        return s
    return "chat" if str((row or {}).get("mod") or "") in CHAT_MODULES else "game"

def _token_rows(now=None):
    """今天的 token 明细（带 side），供按次计价/分组统计。"""
    if not os.path.exists(LOG): return []
    now = now or datetime.now(TZ)
    day = now.strftime("%m-%d")
    out = []
    for line in open(LOG, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if not str(r.get("t", "")).startswith(day): continue
        r["_side"] = _side(r)
        out.append(r)
    return out

def _price(inp, hit, out, peak):
    """一次调用的钱（人民币）。peak 是**这次调用发生时**的价格档。"""
    inp, hit, out = int(inp or 0), int(hit or 0), int(out or 0)
    p_hit = 0.04 if peak else 0.02
    p_miss = 2.0 if peak else 1.0
    p_out = 8.0 if peak else 4.0
    miss = max(0, inp - hit)
    return (hit * p_hit + miss * p_miss + out * p_out) / 1_000_000

def game_usage():
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    for r in _token_rows():
        if r["_side"] != "game": continue
        a["in"] += r.get("in", 0); a["out"] += r.get("out", 0)
        a["hit"] += r.get("hit", 0); a["calls"] += 1
    return a

def game_cost(now=None):
    """今天的 MUD 花费：只算 side=game；逐条按它自己的时刻计价。"""
    now = now or datetime.now(TZ)
    total = 0.0
    for r in _token_rows(now):
        if r["_side"] != "game": continue
        total += _price(r.get("in", 0), r.get("hit", 0) or 0, r.get("out", 0),
                        is_peak(_parse_t(r.get("t"), now)))
    return total

def llm_chat_cost(now=None):
    """QQ 侧经 llmcfg 的调用花费（memory_judge_chat/reconcile/humanize/...）。"""
    now = now or datetime.now(TZ)
    total = 0.0
    for r in _token_rows(now):
        if r["_side"] != "chat": continue
        total += _price(r.get("in", 0), r.get("hit", 0) or 0, r.get("out", 0),
                        is_peak(_parse_t(r.get("t"), now)))
    return total

def chat_usage():
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    for r in _chat_rows():
        a["in"] += r["in"]; a["hit"] += r["hit"]; a["out"] += r["out"]; a["calls"] += 1
    for r in _token_rows():
        if r["_side"] != "chat": continue
        a["in"] += r.get("in", 0); a["hit"] += r.get("hit", 0)
        a["out"] += r.get("out", 0); a["calls"] += 1
    return a

def _chat_rows():
    rows = []
    try:
        lo, hi = _day_range()
        c = sqlite3.connect(f"file:{CHAT_DB}?mode=ro", uri=True)
        for other, cached, out, st in c.execute(
                "select token_input_other, token_input_cached, token_output, start_time "
                "from provider_stats where start_time>=? and start_time<?", (lo, hi)):
            rows.append({"in": (other or 0) + (cached or 0), "hit": cached or 0,
                         "out": out or 0, "at": float(st or 0)})
        c.close()
    except Exception:
        pass
    return rows

def chat_cost(now=None):
    """聊天侧花费：AstrBot provider_stats（按 start_time）+ QQ 侧 llmcfg 调用。"""
    total = 0.0
    for r in _chat_rows():
        try:
            at = datetime.fromtimestamp(float(r["at"]), TZ)
        except Exception:
            at = datetime.now(TZ)
        total += _price(r["in"], r["hit"], r["out"], is_peak(at))
    return total + llm_chat_cost(now)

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

def dsh_cost(now=None):
    if not os.path.exists(DSH_LOG): return 0.0
    now = now or datetime.now(TZ)
    day = now.strftime("%m-%d")
    total = 0.0
    for line in open(DSH_LOG, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if not str(r.get("t", "")).startswith(day): continue
        total += _price(r.get("in", 0), r.get("hit", 0) or 0, r.get("out", 0),
                        is_peak(_parse_t(r.get("t"), now)))
    return total

def cost(a, peak=None):
    """展示用：把一段聚合值按**指定/当前**价格档折算。

    不要拿它做门禁（那正是 09:00 翻倍冻结的成因）；门禁用 game_cost()/total()。
    """
    peak = is_peak() if peak is None else peak
    return _price(a.get("in", 0), a.get("hit", 0), a.get("out", 0), peak)

def total(now=None):
    """(游戏用量, 聊天用量, DSH 用量, 当天总花费)。now 可注入，测试用固定时钟。"""
    g, c, d = game_usage(), chat_usage(), dsh_usage()
    return g, c, d, game_cost(now) + chat_cost(now) + dsh_cost(now)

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
    gc, cc, dc = game_cost(), chat_cost(), dsh_cost()
    if "--modules" in sys.argv:
        for m, a in sorted(by_module().items(), key=lambda x: -cost(x[1])):
            print(f"{m:12s} {a['calls']:>4} 次 | 入 {a['in']:>7} 出 {a['out']:>6} | {cost(a):.4f} 元")
        sys.exit(0)
    if "--check" in sys.argv:
        sys.exit(1 if spent >= CAP_YUAN else 0)
    if "--check-game" in sys.argv:
        sys.exit(1 if gc >= GAME_CAP else 0)
    print(f"游戏预算：{gc:.3f}/{GAME_CAP:.2f} 元（按次计价；单独封顶）")
    print(f"游戏：{g['calls']} 次 | 入 {g['in']} 出 {g['out']} 命中 {g['hit']} | {gc:.3f} 元")
    print(f"聊天：{c['calls']} 次 | 入 {c['in']} 出 {c['out']} 命中 {c['hit']} | {cc:.3f} 元")
    print(f"试点：{d['calls']} 次 | 入 {d['in']} 出 {d['out']} 命中 {d['hit']} | {dc:.3f} 元")
    print(f"合计 {spent:.3f} 元 | 预算 {CAP_YUAN} 元 | 余 {CAP_YUAN - spent:.3f} 元")
