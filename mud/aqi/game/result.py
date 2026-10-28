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


def _head(cmd):
    s = str(cmd or "").strip()
    return s.split()[0].lower() if s else ""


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
