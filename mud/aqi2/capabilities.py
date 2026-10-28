"""能力表：从游戏 help 输出得到的命令目录。"""
from dataclasses import dataclass, field
from aqi2.help import commands

@dataclass
class Capabilities:
    sections: dict = field(default_factory=dict)

    @classmethod
    def from_help(cls, raw):
        c = commands(raw)
        return cls(sections=c)

    def all(self):
        out = set()
        for xs in self.sections.values():
            out.update(xs)
        return out

    def has(self, cmd):
        return str(cmd or "").split()[0].lower() in self.all()

    def by_section(self, name):
        return list(self.sections.get(name) or [])
