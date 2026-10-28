"""容器事实：只从 look item 的 Observation 来。"""
from dataclasses import dataclass

@dataclass
class Container:
    id: str
    level: str = ""
    empty: bool = False
    known: bool = False

    @classmethod
    def from_item(cls, item_id, parsed):
        if not parsed.get("container"):
            return None
        if parsed.get("empty"):
            return cls(id=item_id, empty=True, known=True)
        lv = str(parsed.get("liquid") or "")
        return cls(id=item_id, level=lv, known=bool(lv))
