"""动作结果契约：CLI raw → 明确成功/失败；唯一真相源。

关键：
- 成败只从**可观测 delta**（位置/水食/背包/容器/任务）来；
- `known=False` 表示“这次没法判定成败”，学习层必须跳过；
- 不靠“成功短语表”猜语义；没观测到变化就是 unknown，不是失败；
- 动作后要真正补一次 hp/inventory 观测，delta 才会出现。
"""
import re
from dataclasses import dataclass, field

ERROR = re.compile(
    r"什么？|你不能|没有这样|不能进|进不去|男子的厢房|女子的厢房|走不动|不在这里|没有这个"
    r"|没有东西可以解渴|是空的|已经空|喝太多|吃太饱|没有地方可以装水|不是你能睡的地方|三分钟内睡过"
)
# 一手 raw（/tmp/mud_session.log）：fill hulu 成功 68 次，固定回显就是这一句。
# 只认这一句，不扩展到“装满/满了”等泛词；其他 fill 文本继续 unknown。
FILL_OK = "你将葫芦装满清水"
OBSERVE = {"look", "i", "inventory", "hp", "hpbrief", "score", "sc", "skills",
           "jq", "quest", "time", "date", "localmaps", "help", "list", "who",
           "top", "mudage", "uptime", "version", "id", "finger", "news", "map",
           "maphere", "lookin", "check", "ask", "examine"}
OBSERVE_ONLY = OBSERVE  # 兼容旧名
DIRS = {"north", "south", "east", "west", "northeast", "northwest", "southeast",
        "southwest", "up", "down", "n", "s", "e", "w", "ne", "nw", "se", "sw", "u", "d"}
@dataclass
class ActionResult:
    cmd: str
    raw: str = ""
    before: dict = field(default_factory=dict)
    after: dict = field(default_factory=dict)
    ok: bool = False
    known: bool = True
    error: str = ""
    changes: dict = field(default_factory=dict)
    world: str = "mud"

    @property
    def failed(self):
        return not self.ok


def error_of(raw):
    return ERROR.search(str(raw or ""))


def status_word(result):
    """逐动作结果的唯一措辞：成功 / 没成 / 结果未知。

    unknown 不是 failure，也不能被省略；投影层必须把三态都如实写出来。
    """
    r = result or {}
    if r.get("known") is False:
        return "结果未知"
    if bool(r.get("ok")):
        return "成功"
    return "没成"


def learning_results(cmds, results=None, ok=False, raw="", loc=""):
    """学习用逐命令证据；缺行/错位/未知不得由整轮 ok 补成成功。

    results=None 仅兼容旧的已判定调用；生产入口总是传列表。
    缺 known 的旧结果兼容为已判定，显式 known=False 永远优先于 ok。
    """
    rows = list(results or [])
    out = []
    for i, cmd in enumerate(cmds or []):
        if results is None:
            r = {"cmd": cmd, "ok": bool(ok), "known": True, "raw": raw, "loc": loc}
        elif (i < len(rows) and isinstance(rows[i], dict)
              and str(rows[i].get("cmd") or "").strip() == str(cmd).strip()):
            r = dict(rows[i])
        else:
            r = {"cmd": cmd, "ok": False, "known": False}
        r["known"] = bool(r.get("known", True))
        r["ok"] = r["known"] and bool(r.get("ok"))
        out.append(r)
    return out


def _head(cmd):
    s = str(cmd or "").strip()
    return s.split()[0].lower() if s else ""


# 动作的“期望效果”：成功必须是这个字段朝对的方向变化。
# 一手：pkuxkx feature/liquid.c do_drink() -> me->add("water", 30)；
# do_fill() 只改容器 liquid/remaining，不改玩家水/食。
EFFECT_FIELD = {"drink": "water", "he": "water", "eat": "food"}
FILL_VERBS = {"fill", "zhuang"}


def _rose(changed, field):
    pair = (changed or {}).get(field)
    try:
        return pair is not None and pair[1] > pair[0]
    except Exception:
        return False


def _consumed(changed):
    """背包数量确实少了：吃掉了东西的直接证据（数量快照出现不算）。"""
    pair = (changed or {}).get("inventory_counts")
    if not pair:
        return False
    b, a = pair
    try:
        return any(int((a or {}).get(k, 0)) < int(v) for k, v in (b or {}).items())
    except Exception:
        return False


def _num(d, k):
    """同时兼容顶层字段（CLI）与 hp_num（Body.snapshot）。"""
    if k in d and d.get(k) is not None:
        return d.get(k)
    return (d.get("hp_num") or {}).get(k)


def _changed(before, after):
    b, a = before or {}, after or {}
    out = {}
    if b.get("location") != a.get("location"):
        out["location"] = (b.get("location"), a.get("location"))
    for k in ("water", "food", "qi", "jing", "jingli", "neili", "eff_qi", "eff_jing"):
        bv, av = _num(b, k), _num(a, k)
        if bv is not None and av is not None and bv != av:
            out[k] = (bv, av)
    bi = [str(x).lower() for x in (b.get("inventory") or [])]
    ai = [str(x).lower() for x in (a.get("inventory") or [])]
    if bi != ai:
        out["inventory"] = (bi, ai)
    bc = b.get("inventory_counts") or {}
    ac = a.get("inventory_counts") or {}
    if bc != ac:
        out["inventory_counts"] = (bc, ac)
    return out


def judge(cmd, before, after, raw):
    head = _head(cmd)
    text = str(raw or "")
    err = ERROR.search(text)
    changed = _changed(before, after)

    # 纯观察命令不产生“动作成败”，学习层跳过
    if head in OBSERVE:
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=(not err), known=False, error=err.group(0) if err else "",
                            changes=changed)

    if err:
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=False, known=True, error=err.group(0), changes=changed)

    # 装水只改容器；但协议固定回显“你将葫芦装满清水”是成功的一手证据。
    # 其他 fill 文本（如“动作还没完成”）保持 unknown，不用泛词猜。
    if head in FILL_VERBS:
        # 只认“行首”的协议回显；避免聊天行里出现同一句话被误判。
        fill_ok = any(line.strip().startswith(FILL_OK) for line in text.splitlines())
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=fill_ok, known=fill_ok, changes=changed)

    # 喝/吃：只认期望字段的正向 delta；自然衰减/别的动作不算成功
    if head in EFFECT_FIELD:
        got = _rose(changed, EFFECT_FIELD[head])
        if head == "eat" and _consumed(changed):
            got = True   # 东西确实被吃掉：数量减少是可观测证据
        if got:
            return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                                ok=True, known=True, changes=changed)
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=False, known=False, changes=changed)

    if changed:
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=True, known=True, changes=changed)

    # 没有 delta：不靠回显短语猜成功，一律 unknown；不记失败
    # 移动：没有 look 就无法知道到了哪；有变化才算成功
    if head in DIRS or head == "climb":
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=False, known=False, changes=changed)

    # 打招呼/说话/问话等语义结果：只报错，不判成功
    return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                        ok=False, known=False, changes=changed)
