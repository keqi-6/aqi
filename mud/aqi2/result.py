"""动作结果：CLI raw + before/after 状态。"""
from dataclasses import dataclass, field, asdict
import re

ERROR = re.compile(r"什么？|你不能|没有这样|不能进|进不去|男子的厢房|女子的厢房|走不动|不在这里|没有这个|没有东西可以解渴|是空的|已经空|喝太多|吃太饱")

@dataclass
class ActionResult:
    cmd: str
    raw: str = ""
    before: dict = field(default_factory=dict)
    after: dict = field(default_factory=dict)
    ok: bool = False
    error: str = ""
    changes: dict = field(default_factory=dict)

    @property
    def failed(self):
        return not self.ok

    def to_dict(self):
        return asdict(self)

def judge(cmd, before, after, raw):
    err = ERROR.search(str(raw or ""))
    b = before or {}
    a = after or {}
    changed = {}
    for k in ("water", "food", "qi", "jing", "jingli", "neili"):
        if k in b and k in a and b.get(k) is not None and a.get(k) is not None and b.get(k) != a.get(k):
            changed[k] = (b.get(k), a.get(k))
    if b.get("location") != a.get("location"):
        changed["location"] = (b.get("location"), a.get("location"))
    ok = (not err) and bool(changed)
    return ActionResult(cmd=str(cmd or ""), raw=str(raw or ""), before=b, after=a,
                        ok=ok, error=err.group(0) if err else "", changes=changed)
