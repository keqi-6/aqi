"""已知地点：place_learned 的唯一读写入口。
world.water_here/food_here 只是“此刻在这里确认过”的快捷标记，不另存一份地点表。
"""
from aqi.core import runtime

KEY = "place_learned"
KINDS = ("water", "food", "sleep", "shop", "npc", "quest")

def load():
    d = runtime.load(KEY, {})
    for k in KINDS:
        d.setdefault(k, [])
    return d

def save(d):
    runtime.save(KEY, d)

def learn(kind, room):
    if not kind or not room:
        return False
    d = load()
    arr = d.setdefault(kind, [])
    room = str(room)
    if room not in arr:
        arr.append(room)
        arr[:] = arr[-20:]
        save(d)
    return True

def forget(kind, room):
    d = load()
    arr = d.get(kind) or []
    if room in arr:
        d[kind] = [x for x in arr if x != room]
        save(d)
        return True
    return False

def known(kind, last=True):
    arr = (load().get(kind) or [])
    if not arr:
        return ""
    return arr[-1] if last else arr

def set_here(world, kind, room):
    if not kind:
        return
    world[f"{kind}_here"] = room

def clear_here(world, kind):
    world[f"{kind}_here"] = None

def here(world, kind, room):
    return (world or {}).get(f"{kind}_here") == room
