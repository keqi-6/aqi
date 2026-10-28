"""动作结果契约：CLI raw → 明确成功/失败；唯一真相源。

关键：
- `known=False` 表示“这次没法判定成败”，学习层必须跳过；
- 不能把“没看到变化”一律当失败（移动后没 look、fill 只改容器、eat 只改 hp）；
- 有明确成功回显时，即使这一刻没观察到状态差，也算成功。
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
SUCCESS = (
    ("fill", ("装满清水", "灌满", "装满了")),
    ("drink", ("你喝", "喝了几口", "喝了一口")),
    ("eat", ("你吃", "吃了一口", "吃下", "咬了几口", "啃了几口")),
    ("sleep", ("一觉醒来", "睡了一觉")),
    ("get", ("你捡起", "你拿", "得到", "获得")),
    ("buy", ("你买下", "买下了")),
    ("sell", ("你卖掉", "卖掉了")),
)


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

    # 状态没变时，只认游戏明确的成功/失败回显；否则 unknown，不记失败
    for verb, needles in SUCCESS:
        if head == verb and any(x in text for x in needles):
            return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                                ok=True, known=True, changes=changed)

    # 移动：没有 look 就无法知道到了哪；有变化才算成功
    if head in DIRS or head == "climb":
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=False, known=False, changes=changed)

    # 打招呼/说话/问话等语义结果：只报错，不判成功
    return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                        ok=False, known=False, changes=changed)
