"""动作结果：CLI raw + before/after 状态。

关键：`known=False` 表示“这次没法判定成败”，学习层必须跳过；
不能把“没看到变化”一律当失败（比如移动后没 look、fill 只改容器）。
"""
from dataclasses import dataclass, field, asdict
import re

ERROR = re.compile(r"什么？|你不能|没有这样|不能进|进不去|男子的厢房|女子的厢房|走不动|不在这里|没有这个|没有东西可以解渴|是空的|已经空|喝太多|吃太饱|没有地方可以装水|不是你能睡的地方|三分钟内睡过")
OBSERVE = {"look", "i", "inventory", "hp", "hpbrief", "score", "sc", "skills",
           "jq", "quest", "time", "date", "localmaps", "help", "list", "who",
           "top", "mudage", "uptime", "version", "id", "finger", "news", "map",
           "maphere", "lookin", "check"}
DIRS = {"north", "south", "east", "west", "northeast", "northwest", "southeast",
        "southwest", "up", "down", "n", "s", "e", "w", "ne", "nw", "se", "sw", "u", "d"}
SUCCESS = (
    ("fill", ("装满清水", "灌满", "装满了")),
    ("drink", ("你喝", "喝了几口", "喝了一口")),
    ("eat", ("你吃", "吃了一口", "吃下")),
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

    @property
    def failed(self):
        return not self.ok

    def to_dict(self):
        return asdict(self)


def _head(cmd):
    return str(cmd or "").strip().split()[0].lower() if str(cmd or "").strip() else ""


def _changed(before, after):
    b, a = before or {}, after or {}
    out = {}
    for k in ("water", "food", "qi", "jing", "jingli", "neili", "eff_qi", "eff_jing"):
        if k in b and k in a and b.get(k) is not None and a.get(k) is not None and b.get(k) != a.get(k):
            out[k] = (b.get(k), a.get(k))
    if b.get("location") != a.get("location"):
        out["location"] = (b.get("location"), a.get("location"))
    bi = [str(x).lower() for x in (b.get("inventory") or [])]
    ai = [str(x).lower() for x in (a.get("inventory") or [])]
    if bi != ai:
        out["inventory"] = (bi, ai)
    return out


def judge(cmd, before, after, raw):
    head = _head(cmd)
    text = str(raw or "")
    err = ERROR.search(text)
    changed = _changed(before, after)

    # 纯观察命令不产生“动作成败”，学习层跳过
    if head in OBSERVE:
        return ActionResult(cmd=str(cmd or ""), raw=text, before=before or {}, after=after or {},
                            ok=(not err), known=False, error=err.group(0) if err else "", changes=changed)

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
