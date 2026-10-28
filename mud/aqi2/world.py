"""房间事实：只从 look 观察来。"""
from dataclasses import dataclass, field, asdict

@dataclass
class Room:
    name: str = ""
    desc: str = ""
    exits: list = field(default_factory=list)
    npcs: list = field(default_factory=list)
    items: list = field(default_factory=list)
    weather: dict = field(default_factory=dict)

    @classmethod
    def from_look(cls, parsed):
        return cls(
            name=str(parsed.get("room") or ""),
            desc=str(parsed.get("desc") or ""),
            exits=list(parsed.get("exits") or []),
            npcs=list(parsed.get("npcs") or []),
            items=list(parsed.get("items") or []),
            weather=dict(parsed.get("weather") or {}),
        )

    def to_dict(self):
        return asdict(self)
