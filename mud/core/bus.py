"""事件总线：内核与插件之间只通过事件通信。"""
import json, time

class Bus:
    def __init__(self, path="/opt/qqbot/mud/core/bus.jsonl"):
        self.path = path
        self.subs = {}

    def on(self, topic, fn):
        self.subs.setdefault(topic, []).append(fn)

    def emit(self, topic, payload=None):
        ev = {"t": time.time(), "topic": topic, "payload": payload or {}}
        try:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        except Exception:
            pass
        for fn in self.subs.get(topic, []):
            try: fn(ev)
            except Exception: pass

BUS = Bus()
