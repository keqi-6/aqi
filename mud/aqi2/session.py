"""aqi2 会话：CLI → Observation → Body/Room。不做决策。"""
from aqi2.transport import MudCLI
from aqi2.observe import parse
from aqi2.commands import canonical
from aqi2.body import Body
from aqi2.world import Room
import time

class ObservationError(RuntimeError):
    pass

class Session:
    def __init__(self, cli=None):
        self.cli = cli or MudCLI()
        self.last_body = Body()
        self.last_room = Room()
        self._body_ts = 0
        self._food_water = {}
        self._caps = None

    def run(self, cmd, timeout=12):
        cmd = canonical(cmd)
        return parse(cmd, self.cli.send(cmd, timeout=timeout))

    def body(self):
        hb = self.run("hpbrief").parsed
        now = time.time()
        # 饥渴/状态用低频 hp；hpbrief 不提供
        if now - self._body_ts > 55 or not self._food_water:
            hp = self.run("hp").parsed
            self._food_water = {k: hp.get(k) for k in ("food", "max_food", "water", "max_water", "status_text")}
            self._body_ts = now
        merged = dict(hb)
        merged.update({k: v for k, v in self._food_water.items() if v is not None})
        # hpbrief 缺的用上次 hp 值
        merged.setdefault("water", self._food_water.get("water"))
        merged.setdefault("food", self._food_water.get("food"))
        ages = {"water": now - self._body_ts, "food": now - self._body_ts}
        b = Body.from_hp(merged, at=now, ages=ages)
        if b.water is None or b.food is None or b.qi is None or b.jing is None:
            raise ObservationError("身体不完整：" + repr(merged))
        self.last_body = b
        return self.last_body

    def room(self):
        o = self.run("look")
        self.last_room = Room.from_look(o.parsed)
        return self.last_room

    def capabilities(self):
        if self._caps is None:
            from aqi2.capabilities import Capabilities
            from aqi2.catalog import sections as catalog_sections
            secs = catalog_sections()
            if secs:
                self._caps = Capabilities.from_catalog(secs)
            else:
                # 兜底：旧 fixture / 没有 commands_names.txt 时，才从 help 读
                raw = self.cli.send_paged("help cmds", timeout=20)
                self._caps = Capabilities.from_help(raw)
        return self._caps

    def close(self):
        self.cli.close()
