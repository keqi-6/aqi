"""能力表：命令目录来自 commands_names.txt；help cmds 只提供主题索引。"""
from dataclasses import dataclass, field
from aqi2.help import commands, topics


@dataclass
class Capabilities:
    sections: dict = field(default_factory=dict)
    topics: list = field(default_factory=list)
    source: str = ""

    @classmethod
    def from_catalog(cls, sections, topics=None, source="commands_names.txt"):
        from aqi2.catalog import EXTRA
        secs = dict(sections or {})
        if EXTRA:
            secs.setdefault("实测补充", [])
            for x in sorted(EXTRA):
                if x not in secs["实测补充"]:
                    secs["实测补充"].append(x)
        return cls(sections=secs, topics=list(topics or []), source=source)

    @classmethod
    def from_help(cls, raw):
        # 兼容旧 fixture（help 输出里带“标准命令：”列表）；真机 help cmds 只有主题
        return cls(sections=commands(raw), topics=topics(raw), source="help")

    def all(self):
        out = set()
        for xs in self.sections.values():
            out.update(xs)
        return out

    def has(self, cmd):
        return str(cmd or "").split()[0].lower() in self.all()

    def by_section(self, name):
        return list(self.sections.get(name) or [])

    def is_readonly(self, cmd):
        from aqi2.catalog import is_readonly
        return is_readonly(cmd)

