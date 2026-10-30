"""命令清理：把模型给的命令变成当前状态下可执行的命令。
只做格式/前置条件过滤，不替她选目标。
"""
import re
from aqi.body import canon
from aqi.core.num import num


def clear_room_advice(world, loc):
    """bad_dir 属于当前房间；换房清空，避免旧房间的方向限制被当现在。"""
    loc = str(loc or "")
    if (world or {}).get("_bad_dir_room") != loc:
        world["bad_dir"] = ""
        world["_bad_dir_room"] = loc
    return world


def sanitize(raw_commands, state, world):
    loc = state.get("location") or ""
    out = []
    for c in (raw_commands or []):
        c = str(c).strip()
        if not c:
            continue
        _ma = re.match(r"^ask\s+(.+?)\s+about\s+(.+)$", c, re.I)
        if _ma:
            _npc = _ma.group(1).strip()
            _topic = re.sub(r"[！!。？?，,\s]+$", "", _ma.group(2).strip())
            c = f"ask {_npc} about {_topic}" if _topic else c
            try:
                from aqi.social import npc_ask as _na
                if _topic in (_na.tried(_npc) or []):
                    try:
                        _retry = _na.retryable(_npc, _topic)
                    except Exception:
                        _retry = False
                    if not _retry:
                        world.setdefault("notices", []).append(f"问过{_npc}「{_topic}」了，换个问法")
                        continue
            except Exception:
                pass
        if c.lower() == "sleep":
            try:
                from aqi.mind import info as _info
                if world.get("sleep_here") != (state.get("location") or "") and not _info.bed_here(state):
                    continue
            except Exception:
                pass
        m = re.match(r"^(get|drink|eat|fill)\s+(.+)$", c, re.I)
        if m:
            c = m.group(1).lower() + " " + m.group(2).lower()
            if m.group(1).lower() == "drink":
                try:
                    from aqi.body import containers as _ct
                    from aqi.mind import info as _info
                    if (_ct.peek(m.group(2)).get("level") == "空"
                            and _info.known_water() == loc):
                        world.setdefault("notices", []).append("壶空，直接喝本地水")
                        c = "drink"
                except Exception:
                    pass
        out.append(c)

    allowed = set(state.get("exits") or [])
    clean = []
    for c in out:
        w = c.split()[0].lower()
        if w in canon.DIR_ALIAS and allowed:
            full = canon.DIR_ALIAS[w]
            if full not in allowed:
                world["bad_dir"] = f"这间房没有 {w} 这个方向，能走的是 {sorted(allowed)}"
                world["_bad_dir_room"] = loc
                continue
        clean.append(c)
    return clean
