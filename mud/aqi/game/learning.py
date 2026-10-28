"""动作后的学习：只把可观测结果写回世界/技能，不做决策。"""
import re
import time

def learn_supply(world, st, before, cmds, allout):
    """从 fill/drink/get 的真实结果学习水源、食物点。"""
    pre, post = st.get("hp_num") or {}, before.get("hp_num") or {}
    pre_inv = [str(x).lower() for x in (st.get("inventory") or [])]
    post_inv = [str(x).lower() for x in (before.get("inventory") or [])]
    filled = any(str(c).lower().startswith("fill") for c in (cmds or [])) and bool(
        re.search(r"灌满|装满了|满了", allout or ""))
    got_food = any(str(c).lower().startswith("get") for c in (cmds or [])) and len(post_inv) > len(pre_inv)
    loc = before.get("location") or st.get("location")
    w0, w1 = (pre.get("water") or 0), (post.get("water") or 0)
    cmds_l = [str(c).lower() for c in (cmds or [])]
    if any(c.startswith("fill") for c in cmds_l) and w1 > w0:
        filled = True
    if any(c.startswith("drink") for c in cmds_l) and w1 <= w0:
        try:
            from aqi.body import containers as _ct0
            _ct0.mark_empty("hulu")
        except Exception:
            pass
    if any(c.startswith("fill") for c in cmds_l) and not filled:
        world["water_here"] = None
        world["supply_cooldown"] = time.time()
        try:
            from aqi.mind import navigation as _nav
            d = _nav.learned()
            d["water"] = [x for x in (d.get("water") or []) if x != loc]
            from aqi.core import runtime as _rt
            _rt.save("place_learned", d)
        except Exception:
            pass
        try:
            from aqi.mind import info as _info
            _info.reset("water_location")
        except Exception:
            pass
        world.setdefault("notices", []).append("这里灌不上水，可能不是水源，先换个地方")
    if filled:
        world["water_here"] = loc
        try:
            from aqi.mind import navigation as _nav2, info as _info
            _nav2.learn("water", loc)
            _info.learn_place("water_location", "water", loc)
        except Exception:
            pass
    if got_food:
        world["food_here"] = loc
        try:
            from aqi.mind import navigation as _nav2
            _nav2.learn("food", loc)
        except Exception:
            pass
    return {"filled": filled, "got_food": got_food, "water_here": world.get("water_here")}

def learn_move(world, st, before, cmds):
    """从一次真实移动学习房间/方向/地图边。"""
    from aqi.body import canon
    from aqi.mind import worldmap
    loc = before.get("location") or before.get("room") or ""
    if loc and loc != "未知":
        rooms = world.setdefault("rooms", {})
        if loc not in rooms:
            rooms[loc] = {"exits": before.get("exits", []), "walked": []}
            world["last_new_room_ts"] = time.time()
        try:
            if loc not in worldmap.load().get("rooms", {}):
                world["last_new_room_ts"] = time.time()
        except Exception:
            pass
    prev = st.get("location") or ""
    dirs = []
    for x in (cmds or []):
        x = str(x).lower()
        if x in canon.DIR_ALIAS:
            dirs.append(x)
        elif x.startswith("climb"):
            dirs.append("up" if "up" in x else "down")
    if prev and loc and prev != loc and len(dirs) == 1:
        m = worldmap.load()
        worldmap.record_move(m, prev, dirs[0], loc, True)
        worldmap.save(m)
    world["last_dir"] = dirs[0] if dirs else ""
    return {"from": prev, "to": loc, "dir": world["last_dir"]}
