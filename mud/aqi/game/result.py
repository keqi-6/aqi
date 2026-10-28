"""动作结果契约：CLI raw → 明确成功/失败，不靠命令回显。"""
import re
from dataclasses import dataclass, field

ERROR = re.compile(r"什么？|你不能|没有这样|不能进|进不去|男子的厢房|女子的厢房|走不动|不在这里|没有这个")
OBSERVE_ONLY = {"look", "ask", "hp", "i", "sc", "score", "skills", "jq", "list", "help", "examine"}

@dataclass
class ActionResult:
    cmd: str
    raw: str = ""
    before: dict = field(default_factory=dict)
    after: dict = field(default_factory=dict)
    ok: bool = False
    error: str = ""
    changes: dict = field(default_factory=dict)
    world: str = "mud"

    @property
    def failed(self):
        return not self.ok

def error_of(raw):
    return ERROR.search(str(raw or ""))

def judge(cmd, before, after, raw):
    """只按可观测事实判成功：位置/水/食物/背包变化，或纯观察命令无报错。"""
    c = str(cmd or "").strip()
    head = c.split()[0].lower() if c else ""
    err = error_of(raw)
    b = before or {}
    a = after or {}
    bhp, ahp = b.get("hp_num") or {}, a.get("hp_num") or {}
    changed = {}
    if b.get("location") != a.get("location"):
        changed["location"] = (b.get("location"), a.get("location"))
    for k in ("water", "food", "qi", "jing", "jingli", "neili", "eff_qi", "eff_jing"):
        if bhp.get(k) != ahp.get(k):
            changed[k] = (bhp.get(k), ahp.get(k))
    bi = [str(x).lower() for x in (b.get("inventory") or [])]
    ai = [str(x).lower() for x in (a.get("inventory") or [])]
    if bi != ai: changed["inventory"] = (bi, ai)
    bc = b.get("inventory_counts") or {}
    ac = a.get("inventory_counts") or {}
    if bc != ac: changed["inventory_counts"] = (bc, ac)
    ok = (not err) and (bool(changed) or head in OBSERVE_ONLY)
    return ActionResult(cmd=c, raw=str(raw or ""), before=b, after=a, ok=ok,
                        error=err.group(0) if err else "", changes=changed)
