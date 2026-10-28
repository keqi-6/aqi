"""aqi2 会话：CLI → Observation → Body/Room。不做决策。"""
from aqi2.transport import MudCLI
from aqi2.observe import parse
from aqi2.body import Body
from aqi2.world import Room

class Session:
    def __init__(self, cli=None):
        self.cli = cli or MudCLI()
        self.last_body = Body()
        self.last_room = Room()

    def run(self, cmd, timeout=12):
        return parse(cmd, self.cli.send(cmd, timeout=timeout))

    def body(self):
        o = self.run("hp")
        self.last_body = Body.from_hp(o.parsed)
        return self.last_body

    def room(self):
        o = self.run("look")
        self.last_room = Room.from_look(o.parsed)
        return self.last_room

    def close(self):
        self.cli.close()
