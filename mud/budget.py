"""新实例：store.db 事务预留/结算；旧实例：游戏 JSONL + AstrBot provider_stats。

以下历史价格描述仅适用于未设置 AQI_INSTANCE 的旧实例。
新实例价格由显式配置提供，每次调用固定快照，JSONL 仅作诊断。
**旧实例计价口径：每条调用按它发生的那一刻的价格结算（M1）。**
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
from aqi.core.paths import TOKEN_USAGE, INSTANCE, DATA, MODEL_CONFIG, resource
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation, ROUND_CEILING
from pathlib import Path
import uuid

LOG = TOKEN_USAGE
CHAT_DB = resource("AQI_CHAT_DB", "chat_usage.db", "/opt/astrbot/data/data_v4.db")
DSH_LOG = resource("AQI_DSH_LOG", "dsh_usage.jsonl", "/tmp/dsh_usage.jsonl")
CAP_YUAN = float(os.environ.get("DAILY_CAP_YUAN", "1.0"))
# 没有 side 字段的旧日志按模块名归类（安全网）：这些是 QQ 侧调用，记 chat。
CHAT_MODULES = {"memory_judge_chat", "chat_summary", "group_style", "group_memory",
                "reconcile", "humanize", "self_note", "world_guard"}
GAME_CAP = float(os.environ.get("GAME_CAP_YUAN", "0.95"))
TZ = ZoneInfo("Asia/Shanghai")
LEDGER = os.path.join(DATA, "store.db")
NANO = 1_000_000_000


class BudgetError(RuntimeError):
    """不可降级为放行的计费错误。"""


class BudgetUnavailable(BudgetError):
    pass


class BudgetPaused(BudgetError):
    def __init__(self, message, state="budget_paused"):
        self.state = state
        super().__init__(message)


def _now():
    return datetime.now(TZ)


def _money(value):
    try:
        d = Decimal(str(value))
        if not d.is_finite() or d < 0:
            raise ValueError()
        return d
    except (InvalidOperation, ValueError):
        raise BudgetUnavailable("费用必须为有限非负人民币金额") from None


def _nano(value):
    n = int((_money(value) * NANO).to_integral_value(rounding=ROUND_CEILING))
    if n > 2**62:
        raise BudgetUnavailable("费用超过账本表示范围")
    return n


def _integer(value, minimum=0):
    if type(value) is not int or value < minimum:
        raise BudgetUnavailable("token 数量/上限必须为非负整数")
    return value


def _config():
    try:
        with open(MODEL_CONFIG, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        raise BudgetUnavailable("实例模型/预算配置不可读") from None


def policy(config):
    try:
        b = config.get("budget", {})
        target, wind, hard = [_nano(b.get(k, d)) for k, d in (
            ("target_cny", 20), ("wind_down_cny", 24), ("hard_cny", 30))]
        if not 0 < target <= wind <= hard <= 30 * NANO:
            raise BudgetUnavailable("预算需满足 0 < 目标 <= 收缩 <= 硬限额 <= 30元")
        return {"target": target, "wind": wind, "hard": hard}
    except (AttributeError, TypeError):
        raise BudgetUnavailable("预算配置格式无效") from None


def price(config, model):
    try:
        p = config["pricing"][model]
        if p["currency"] != "CNY":
            raise BudgetUnavailable("价格必须使用人民币，不能静默换汇")
        out = {k: str(_money(p[k])) for k in (
            "input_per_million", "cached_input_per_million", "output_per_million")}
        out.update({k: _integer(p[k], 1) for k in ("input_token_limit", "output_token_limit")})
        return out
    except (KeyError, TypeError):
        raise BudgetUnavailable("缺少模型价格或服务商 token 上界: " + str(model)) from None


def _charge(p, inp, hit, out):
    value = ((inp - hit) * _money(p["input_per_million"])
             + hit * _money(p["cached_input_per_million"])
             + out * _money(p["output_per_million"])) / 1_000_000
    return _nano(value)


@contextmanager
def _ledger(check=True):
    c = None
    try:
        # mode=rw deliberately refuses to recreate a missing money ledger.
        c = sqlite3.connect(Path(LEDGER).absolute().as_uri() + "?mode=rw",
                            uri=True, timeout=5, isolation_level=None)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA synchronous=FULL")
        c.execute("BEGIN IMMEDIATE")
        if check:
            meta = dict(c.execute("SELECT key,value FROM budget_meta").fetchall())
            if meta.get("schema") != "1" or meta.get("instance") != INSTANCE:
                raise BudgetUnavailable("账本版本或实例归属不匹配")
        yield c
        c.commit()
    except BudgetError:
        if c is not None:
            c.rollback()
        raise
    except (sqlite3.Error, OSError, ValueError) as e:
        if c is not None:
            c.rollback()
        raise BudgetUnavailable("费用账本不可用: " + type(e).__name__) from None
    finally:
        if c is not None:
            c.close()


def initialize_ledger():
    """仅供显式初始化；不清空已有账目，不把旧 JSONL 当作零费用。"""
    if not INSTANCE:
        raise BudgetUnavailable("事务账本只用于独立新实例")
    with _ledger(check=False) as c:
        exists = c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='budget_meta'").fetchone()
        if exists:
            meta = dict(c.execute("SELECT key,value FROM budget_meta").fetchall())
            if meta.get("schema") != "1" or meta.get("instance") != INSTANCE:
                raise BudgetUnavailable("已有账本不兼容，不覆盖")
            c.execute("SELECT id FROM budget_calls LIMIT 1")
            return
        if os.path.exists(LOG) and os.path.getsize(LOG):
            raise BudgetUnavailable("存在旧用量日志，必须先核对迁移，不能初始化为零")
        c.execute("CREATE TABLE budget_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL)")
        c.execute("""CREATE TABLE budget_calls(
            id TEXT PRIMARY KEY, day TEXT NOT NULL, created TEXT NOT NULL,
            model TEXT NOT NULL, provider TEXT NOT NULL, module TEXT NOT NULL,
            purpose TEXT NOT NULL, reserved INTEGER NOT NULL CHECK(reserved>=0),
            actual INTEGER CHECK(actual>=0), state TEXT NOT NULL
                CHECK(state IN ('reserved','unknown','settled')),
            price TEXT NOT NULL, output_limit INTEGER NOT NULL,
            usage TEXT, settled_day TEXT, detail TEXT NOT NULL DEFAULT '')""")
        c.execute("CREATE INDEX budget_calls_day ON budget_calls(day,state)")
        c.executemany("INSERT INTO budget_meta VALUES(?,?)", [("schema", "1"), ("instance", INSTANCE)])


def _meta_set(c, key, value):
    c.execute("INSERT OR REPLACE INTO budget_meta(key,value) VALUES(?,?)", (key, value))


def _summary(c, p, day):
    r = c.execute("""SELECT
        COALESCE(SUM(CASE WHEN state='settled' AND day=? THEN actual ELSE 0 END),0),
        COALESCE(SUM(CASE WHEN state!='settled' THEN reserved ELSE 0 END),0),
        COALESCE(SUM(CASE WHEN state='settled' AND day!=? AND settled_day=? THEN actual ELSE 0 END),0)
        FROM budget_calls""", (day, day, day)).fetchone()
    spent, held, carry = map(int, r)
    exposure = spent + held + carry
    meta = dict(c.execute("SELECT key,value FROM budget_meta").fetchall())
    state = ("fault" if meta.get("fault") else "budget_paused" if
             meta.get("paused_day") == day or exposure >= p["hard"] else
             "wind_down" if exposure >= p["wind"] else "active")
    return {"day": day, "spent_nano": spent, "held_nano": held,
            "carry_nano": carry, "exposure_nano": exposure, "state": state,
            "reason": meta.get("fault", "") or
                      (meta.get("pause_reason", "") if meta.get("paused_day") == day else "")}


def ledger_summary(config=None, now=None):
    p = policy(_config() if config is None else config)
    at = (now or _now()).astimezone(TZ)
    with _ledger() as c:
        out = _summary(c, p, at.date().isoformat())
    for k in ("spent", "held", "carry", "exposure"):
        out[k + "_cny"] = out[k + "_nano"] / NANO
    out.update({k + "_cny": v / NANO for k, v in p.items()})
    return out


def preflight(config, allow_finish=False):
    if not config:
        raise BudgetUnavailable("模型配置未启用或不可用")
    for model in {config["model"], config["deep_model"]}:
        price(config, model)
    s = ledger_summary(config)
    if s["state"] != "active" and not (allow_finish and s["state"] == "wind_down"):
        raise BudgetPaused(s["state"] + ": " + s["reason"], state=s["state"])
    return s


def reserve(config, model, module, max_tokens, purpose="normal"):
    if purpose not in ("normal", "finish"):
        raise BudgetUnavailable("未知预算调用用途")
    p, rates = policy(config), price(config, model)
    limit = _integer(max_tokens, 1)
    if limit > rates["output_token_limit"]:
        raise BudgetUnavailable("请求输出上限超过已声明的服务商上界")
    worst = dict(rates)
    worst["input_per_million"] = str(max(_money(rates["input_per_million"]),
                                         _money(rates["cached_input_per_million"])))
    amount = _charge(worst, rates["input_token_limit"], 0, limit)
    now = _now()
    day, rid, blocked = now.date().isoformat(), uuid.uuid4().hex, ""
    with _ledger() as c:
        s = _summary(c, p, day)
        if s["state"] in ("fault", "budget_paused"):
            raise BudgetPaused(s["state"] + ": " + s["reason"], state=s["state"])
        if s["exposure_nano"] + amount > p["hard"]:
            _meta_set(c, "paused_day", day)
            _meta_set(c, "pause_reason", "insufficient_reservation")
            blocked = "budget_paused: 余额不足以预留最大费用"
        elif purpose != "finish" and s["exposure_nano"] + amount > p["wind"]:
            blocked = "wind_down: 保留结束当前活动的额度"
        elif purpose != "finish" and s["state"] == "wind_down":
            blocked = "wind_down: 非必要调用已停止"
        else:
            c.execute("""INSERT INTO budget_calls
                (id,day,created,model,provider,module,purpose,reserved,state,price,output_limit)
                VALUES(?,?,?,?,?,?,?,?,'reserved',?,?)""",
                (rid, day, now.isoformat(), model, config.get("api", ""), str(module),
                 purpose, amount, json.dumps(rates, sort_keys=True), limit))
    if blocked:
        raise BudgetPaused(blocked, state="wind_down" if blocked.startswith("wind_down:") else "budget_paused")
    return rid


def mark_unknown(rid, reason="network_error"):
    with _ledger() as c:
        r = c.execute("SELECT state FROM budget_calls WHERE id=?", (rid,)).fetchone()
        if not r:
            raise BudgetUnavailable("预留编号不存在")
        if r[0] != "settled":
            c.execute("UPDATE budget_calls SET state='unknown',detail=? WHERE id=?",
                      (str(reason)[:80], rid))


def _usage(usage):
    try:
        inp = _integer(usage["prompt_tokens"])
        out = _integer(usage["completion_tokens"])
        details = usage.get("prompt_tokens_details") or {}
        hit = _integer(usage.get("prompt_cache_hit_tokens", details.get("cached_tokens", 0)))
        if "cached_tokens" in details and _integer(details["cached_tokens"]) != hit:
            raise BudgetUnavailable("缓存计费字段不一致")
        if hit > inp:
            raise BudgetUnavailable("缓存 token 超过输入 token")
        return {"in": inp, "hit": hit, "out": out}
    except (KeyError, TypeError, AttributeError):
        raise BudgetUnavailable("缺少有效的模型用量回执") from None


def settle(rid, usage):
    try:
        u = _usage(usage)
    except BudgetError:
        mark_unknown(rid, "invalid_usage")
        raise
    encoded = json.dumps(u, sort_keys=True)
    violation = False
    with _ledger() as c:
        r = c.execute("SELECT * FROM budget_calls WHERE id=?", (rid,)).fetchone()
        if not r:
            raise BudgetUnavailable("预留编号不存在")
        if r["state"] == "settled":
            if r["usage"] != encoded:
                raise BudgetUnavailable("重复结算的回执不一致")
            return r["actual"]
        rates = json.loads(r["price"])
        actual = _charge(rates, u["in"], u["hit"], u["out"])
        violation = (u["in"] > rates["input_token_limit"] or u["out"] > r["output_limit"]
                     or actual > r["reserved"])
        c.execute("""UPDATE budget_calls SET actual=?,state='settled',usage=?,settled_day=?,detail=?
                     WHERE id=?""", (actual, encoded, _now().date().isoformat(),
                                      "usage_bounds_exceeded" if violation else "", rid))
        if violation:
            _meta_set(c, "fault", "usage_bounds_exceeded")
    if violation:
        raise BudgetUnavailable("供应商用量突破预留上界，已记实际费用并停止后续调用")
    return actual


def ledger_usage(now=None):
    out = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    day = (now or _now()).astimezone(TZ).date().isoformat()
    with _ledger() as c:
        rows = c.execute("SELECT usage FROM budget_calls WHERE day=?", (day,)).fetchall()
        for r in rows:
            out["calls"] += 1
            if r[0]:
                u = json.loads(r[0])
                for k in ("in", "out", "hit"):
                    out[k] += u[k]
    return out

def is_peak(now=None):
    now = now or datetime.now(TZ)
    if now.weekday() >= 5:
        return False
    return (9 <= now.hour < 12) or (14 <= now.hour < 18)

def _day_range(now=None):
    now = (now or _now()).astimezone(TZ)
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
    now = (now or _now()).astimezone(TZ)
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

def game_usage(now=None):
    if INSTANCE:
        return ledger_usage(now)
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    for r in _token_rows(now):
        if r["_side"] != "game": continue
        a["in"] += r.get("in", 0); a["out"] += r.get("out", 0)
        a["hit"] += r.get("hit", 0); a["calls"] += 1
    return a

def game_cost(now=None):
    """今天的 MUD 花费：只算 side=game；逐条按它自己的时刻计价。"""
    if INSTANCE:
        return ledger_summary(now=now)["spent_cny"]
    now = (now or _now()).astimezone(TZ)
    total = 0.0
    for r in _token_rows(now):
        if r["_side"] != "game": continue
        total += _price(r.get("in", 0), r.get("hit", 0) or 0, r.get("out", 0),
                        is_peak(_parse_t(r.get("t"), now)))
    return total

def llm_chat_cost(now=None):
    """QQ 侧经 llmcfg 的调用花费（memory_judge_chat/reconcile/humanize/...）。"""
    now = (now or _now()).astimezone(TZ)
    total = 0.0
    for r in _token_rows(now):
        if r["_side"] != "chat": continue
        total += _price(r.get("in", 0), r.get("hit", 0) or 0, r.get("out", 0),
                        is_peak(_parse_t(r.get("t"), now)))
    return total

def chat_usage(now=None):
    now = (now or _now()).astimezone(TZ)
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    for r in _chat_rows(now):
        a["in"] += r["in"]; a["hit"] += r["hit"]; a["out"] += r["out"]; a["calls"] += 1
    for r in _token_rows(now):
        if r["_side"] != "chat": continue
        a["in"] += r.get("in", 0); a["hit"] += r.get("hit", 0)
        a["out"] += r.get("out", 0); a["calls"] += 1
    return a

def _chat_rows(now=None):
    rows = []
    if INSTANCE:
        return rows
    try:
        lo, hi = _day_range(now)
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
    now = (now or _now()).astimezone(TZ)
    total = 0.0
    for r in _chat_rows(now):
        try:
            at = datetime.fromtimestamp(float(r["at"]), TZ)
        except Exception:
            at = now
        total += _price(r["in"], r["hit"], r["out"], is_peak(at))
    return total + llm_chat_cost(now)

def dsh_usage(now=None):
    a = {"in": 0, "out": 0, "hit": 0, "calls": 0}
    if not os.path.exists(DSH_LOG): return a
    day = (now or _now()).astimezone(TZ).strftime("%m-%d")
    for line in open(DSH_LOG, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if not str(r.get("t", "")).startswith(day): continue
        a["in"] += r.get("in", 0); a["hit"] += r.get("hit", 0); a["out"] += r.get("out", 0)
        a["calls"] += 1
    return a

def dsh_cost(now=None):
    if not os.path.exists(DSH_LOG): return 0.0
    now = (now or _now()).astimezone(TZ)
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
    """同一北京时间日期的（游戏用量、聊天用量、DSH 用量、费用）。"""
    now = (now or _now()).astimezone(TZ)
    if INSTANCE:
        empty = {"in": 0, "out": 0, "hit": 0, "calls": 0}
        return ledger_usage(now), dict(empty), dict(empty), ledger_summary(now=now)["spent_cny"]
    g, c, d = game_usage(now), chat_usage(now), dsh_usage(now)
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
    if INSTANCE:
        try:
            if "--init-ledger" in sys.argv:
                initialize_ledger()
                print("实例费用账本已初始化（已有账目不重置）")
            elif "--check" in sys.argv or "--check-game" in sys.argv:
                from aqi.core.llmcfg import creds
                preflight(creds())
            else:
                print(json.dumps(ledger_summary(), ensure_ascii=False, indent=2))
        except BudgetError as e:
            print("budget_blocked:", str(e), file=sys.stderr)
            sys.exit(1)
        sys.exit(0)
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
