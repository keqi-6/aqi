"""身体事实：只从 CLI hp 观察来，不猜。"""
from dataclasses import dataclass, asdict

@dataclass
class Body:
    water: int = 0
    max_water: int = 300
    food: int = 0
    max_food: int = 300
    qi: int = 0
    max_qi: int = 100
    jing: int = 0
    max_jing: int = 125
    jingli: int = 0
    max_jingli: int = 100
    neili: int = 0
    max_neili: int = 0
    status: str = ""

    @classmethod
    def from_hp(cls, parsed):
        def g(k, d=0):
            v = parsed.get(k)
            return int(v) if isinstance(v, (int, float)) else d
        return cls(
            water=g("water"), max_water=g("max_water", 300),
            food=g("food"), max_food=g("max_food", 300),
            qi=g("qi"), max_qi=g("max_qi", 100),
            jing=g("jing"), max_jing=g("max_jing", 125),
            jingli=g("jingli"), max_jingli=g("max_jingli", 100),
            neili=g("neili"), max_neili=g("max_neili"),
            status=str(parsed.get("status_text") or ""),
        )

    def ratio(self, key):
        cur = getattr(self, key, 0)
        mx = getattr(self, "max_" + key, 0) or 0
        return (cur / mx) if mx else 0.0

    def to_dict(self):
        return asdict(self)
