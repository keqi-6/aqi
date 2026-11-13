"""Observation：一条 CLI 回显的结构化事实。"""
from dataclasses import dataclass, field, asdict
import time

from aqi.observe import parsers

@dataclass
class Observation:
    cmd: str
    raw: str
    at: float = field(default_factory=time.time)
    parsed: dict = field(default_factory=dict)
    error: str = ""

    def get(self, key, default=None):
        return self.parsed.get(key, default)

    def to_dict(self):
        return asdict(self)

def parse(cmd, raw):
    cmd = str(cmd or "").strip()
    raw = str(raw or "")
    try:
        p = parsers.dispatch(cmd, raw)
    except Exception as e:
        return Observation(cmd=cmd, raw=raw, error=f"{type(e).__name__}: {e}")
    return Observation(cmd=cmd, raw=raw, parsed=p or {})
