"""身体事实：只从 CLI hp 观察来，不猜。"""
from dataclasses import dataclass, asdict, field
import time

@dataclass
class Body:
    water: int | None = None
    max_water: int | None = None
    food: int | None = None
    max_food: int | None = None
    qi: int | None = None
    max_qi: int | None = None
    jing: int | None = None
    max_jing: int | None = None
    jingli: int | None = None
    max_jingli: int | None = None
    neili: int | None = None
    max_neili: int | None = None
    status: str = ""
    observed_at: float = 0.0
    ages: dict = field(default_factory=dict)

    @classmethod
    def from_hp(cls, parsed, at=None, ages=None):
        def g(k, d=None):
            v = parsed.get(k)
            return int(v) if isinstance(v, (int, float)) else d
        return cls(
            water=g("water"), max_water=g("max_water"),
            food=g("food"), max_food=g("max_food"),
            qi=g("qi"), max_qi=g("max_qi"),
            jing=g("jing"), max_jing=g("max_jing"),
            jingli=g("jingli"), max_jingli=g("max_jingli"),
            neili=g("neili"), max_neili=g("max_neili"),
            status=str(parsed.get("status_text") or ""),
            observed_at=float(at or time.time()),
            ages=dict(ages or {}),
        )

    def ratio(self, key):
        cur = getattr(self, key, None)
        mx = getattr(self, "max_" + key, None)
        return (cur / mx) if (cur is not None and mx) else None

    def to_dict(self):
        return asdict(self)
