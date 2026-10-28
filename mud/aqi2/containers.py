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
        lv = str(parsed.get("liquid") or "")
        if lv:
            return cls(id=item_id, level=lv, known=True)
        # 未知：既不是空，也不是满
        return cls(id=item_id, level="未知", known=False)
