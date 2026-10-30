"""自我状态异常检测：她能不能注意到"我最近不对劲"。
规则是数据，命中后写成第一人称的自省，进 self.md。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json

RULES = [
    {"id": "starving", "why": "我总把自己拖到快没吃的才动",
     "when": lambda w, s: (s.get("hp_num") or {}).get("food", 999) < 10},
    {"id": "thirsty", "why": "我总是渴到不行才去找水",
     "when": lambda w, s: (s.get("hp_num") or {}).get("water", 999) < 10},
    {"id": "tired", "why": "我很久没睡过整觉了，一直很疲倦",
     "when": lambda w, s: "疲倦" in (s.get("status_text") or "")},
    {"id": "stuck", "why": "我在一个地方待了太久，走不出去",
     "when": lambda w, s: len({e.get("task", "")[:6] for e in (w.get("log") or [])[-8:]}) <= 2},
    {"id": "repeat", "why": "我一直在重复同一件事，没有进展",
     "when": lambda w, s: len(set((w.get("plan_hist") or [])[-3:])) == 1 and len(w.get("plan_hist") or []) >= 3},
    {"id": "death", "why": "我死过一次，得记住那次是怎么走到那一步的",
     "when": lambda w, s: bool(w.get("dead"))},
]

def detect(world, state):
    out = []
    for r in RULES:
        try:
            if r["when"](world, state): out.append({"id": r["id"], "note": r["why"]})
        except Exception:
            continue
    return out

def record(notes):
    """写进她的本子（去重），返回新写入的条数。"""
    from aqi.memory import selfmodel
    n = 0
    for x in notes:
        if selfmodel.add(x["note"], "我想改的地方"):
            n += 1
    return n

if __name__ == "__main__":
    from aqi.core.paths import rt
    w = json.load(open(rt("world.json")))
    print(detect(w, w.get("last_state", {})))
