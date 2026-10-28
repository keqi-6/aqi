"""命令清理：把模型给的命令变成当前状态下可执行的命令。
只做格式/前置条件过滤，不替她选目标。
"""
import re
from aqi.body import canon
from aqi.core.num import num

def sanitize(raw_commands, state, world):
    out = []
    for c in (raw_commands or []):
        c = str(c).strip()
        if not c:
            continue
        _ma = re.match(r"^ask\s+(.+?)\s+about\s+(.+)$", c, re.I)
        if _ma:
            try:
                from aqi.social import npc_ask as _na
                if str(_ma.group(2)).strip() in (_na.tried(_ma.group(1).strip()) or []):
                    world.setdefault("notices", []).append(f"问过{_ma.group(1)}「{_ma.group(2)}」了，换个问法")
                    continue
            except Exception:
                pass
        if c.lower() == "sleep":
            try:
                from aqi.mind import info as _info
                _hp = state.get("hp_num") or {}
                if num(_hp, "water") <= 0 or num(_hp, "food") <= 0:
                    continue
                if not _info.bed_here(state):
                    continue
            except Exception:
                pass
        m = re.match(r"^(get|drink|eat|fill)\s+(.+)$", c, re.I)
        if m:
            c = m.group(1).lower() + " " + m.group(2).lower()
        out.append(c)

    allowed = set(state.get("exits") or [])
    clean = []
    for c in out:
        w = c.split()[0].lower()
        if w in canon.DIR_ALIAS and allowed:
            full = canon.DIR_ALIAS[w]
            if full not in allowed:
                world["bad_dir"] = f"这间房没有 {w} 这个方向，能走的是 {sorted(allowed)}"
                continue
        clean.append(c)
    return clean
