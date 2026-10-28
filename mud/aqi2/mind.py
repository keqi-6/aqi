"""需求与候选：从 Body/Room 事实产生驱力和候选，只评分，不执行。"""
from dataclasses import dataclass, field
from aqi2.observe import parse

@dataclass
class Drive:
    water: float = 0.0
    food: float = 0.0
    sleep: float = 0.0
    safety: float = 0.0
    social: float = 0.0
    competence: float = 0.0
    curiosity: float = 0.0

@dataclass
class Candidate:
    cmd: str
    why: str = ""
    effects: dict = field(default_factory=dict)
    cost: float = 0.1
    score: float = 0.0

def drives(body):
    wet = body.ratio("water")
    food = body.ratio("food")
    # 未知不是 0，也不是满：用中间值，避免假装知道
    if wet is None: wet = 0.5
    if food is None: food = 0.5
    tired = 0.65 if "疲倦" in (body.status or "") else 0.2
    return Drive(
        water=max(0.0, 0.85 - wet),
        food=max(0.0, 0.85 - food),
        sleep=tired,
        safety=0.0,
        social=0.2,
        competence=0.2,
        curiosity=0.2,
    )

def candidates(body, room, inventory, containers=None):
    out = []
    inv = [str(x) for x in (inventory or [])]
    has_hulu = any("hulu" in x.lower() for x in inv)
    has_food = any(x.lower() in ("ye guo", "guo", "food") for x in inv)
    if has_hulu:
        c = (containers or {}).get("hulu")
        if c is None or not c.known:
            out.append(Candidate("look Hulu", "先确认壶里有没有水", {"competence": 0.05}, 0.02))
        if c is not None and not c.empty:
            out.append(Candidate("drink Hulu", "壶里有水", {"water": 0.25}, 0.05))
        if c is not None and c.empty:
            out.append(Candidate("fill Hulu", "壶是空的，先灌水", {"water": 0.0}, 0.12))
    if has_food:
        out.append(Candidate("eat Ye guo", "身上有吃的", {"food": 0.30}, 0.05))
    for d in (room.exits or []):
        out.append(Candidate(d, "没走过的出口", {"curiosity": 0.10}, 0.10))
    out.append(Candidate("look", "看看四周", {"curiosity": 0.03}, 0.01))
    out.append(Candidate("hp", "看看身体", {"competence": 0.02}, 0.01))
    return out

def score(c, drv):
    d = drv.__dict__
    total = 0.0
    for k, gain in (c.effects or {}).items():
        if k in d:
            total += max(0.0, d[k]) * float(gain)
    total -= c.cost
    c.score = round(total, 4)
    return c

def choose(body, room, inventory, containers=None):
    drv = drives(body)
    cs = candidates(body, room, inventory, containers)
    for c in cs:
        score(c, drv)
    cs.sort(key=lambda x: -x.score)
    return drv, cs
