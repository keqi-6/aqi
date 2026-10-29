"""临时路线指引：别人口述的“往南、过桥、再往东”，不是地图。
- 逐步执行，每步后核对落脚点/路标
- 不符就停，标记低置信，回去再问；不硬走
- 走通后才把边记进地图
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "guidance"

def load(world):
    return (world or {}).get(KEY) or {}

def active(world):
    g = load(world)
    return (bool(g.get("steps")) and int(g.get("i", 0)) < len(g.get("steps") or [])
            and not g.get("lost") and time.time() - float(g.get("ts") or 0) < 1800)

def start(world, steps, target="", source="npc", conf=0.5):
    steps = [s for s in (steps or []) if s.get("dir")]
    if not steps: return None
    world[KEY] = {"steps": steps[:24], "i": 0, "target": str(target)[:40],
                  "source": str(source)[:60], "conf": float(conf or 0.5),
                  "ts": time.time(), "fails": 0, "lost": False, "verified": 0}
    return world[KEY]

def next_step(world):
    g = load(world); i = int(g.get("i", 0))
    return g.get("steps", [])[i] if 0 <= i < len(g.get("steps") or []) else None

def advance(world):
    g = load(world)
    g["i"] = int(g.get("i", 0)) + 1
    if g["i"] >= len(g.get("steps") or []): g["done"] = True
    world[KEY] = g

def clear(world):
    """显式清除：写 tombstone，不 pop。

    brain._merge_world 是合并语义，pop 不会删磁盘上的旧键；必须留下可覆盖的
    状态，否则失效指引会被下一轮读回来（15:06 真机：4 步全停在“指引和出口不符”）。
    """
    world[KEY] = {"steps": [], "i": 0, "target": "", "source": "cleared",
                  "conf": 0.0, "ts": time.time(), "fails": 0, "lost": True,
                  "verified": 0, "cleared": True}

def _text(st):
    return " ".join(str(st.get(k) or "") for k in ("location", "desc", "screen", "status_text"))

def verify(world, before, after, out=""):
    """返回 {ok, why}；只信观测到的变化，不信"应该到了"。"""
    g = load(world); step = next_step(world)
    if not step: return {"ok": False, "why": "没有下一步"}
    d = step.get("dir")
    b, a = str((before or {}).get("location") or ""), str((after or {}).get("location") or "")
    if b and a and b == a:
        return {"ok": False, "why": "走了没动"}
    expect = str(step.get("to") or "")
    if expect and a and expect not in a and a not in expect:
        # 路标对上也算暂时走对
        lm = str(step.get("landmark") or "")
        if lm and lm in _text(after):
            return {"ok": True, "why": "到了路标：" + lm, "landmark": True}
        return {"ok": False, "why": f"预计到{expect}，实际到{a}"}
    lm = str(step.get("landmark") or "")
    if lm and lm not in _text(after):
        return {"ok": True, "why": "到了新房间，没看到路标，先记下", "uncertain": True}
    return {"ok": True, "why": "到了：" + (a or "新房间")}

def note(world, ok, why=""):
    g = load(world)
    if not g: return
    if ok:
        g["verified"] = int(g.get("verified", 0)) + 1
        g["conf"] = min(1.0, float(g.get("conf", 0.5)) + 0.1)
    else:
        g["fails"] = int(g.get("fails", 0)) + 1
        g["conf"] = max(0.0, float(g.get("conf", 0.5)) - 0.2)
        if g["fails"] >= 2:
            g["lost"] = True
    world[KEY] = g
    return g

def parse_hint(text, state=None, world=None):
    """NPC 口述路线 → 只是“听说”（steps/target），不建立执行中的指引。"""
    import re
    t = str(text or "")
    dirs = re.findall(r"(north|south|east|west|up|down|东|南|西|北|左|右)", t, re.I)
    if len(dirs) < 2: return None
    try:
        from aqi.mind import understand
        u = understand.parse("directions", t, state or {}, world)
        if u and u.get("steps"):
            return {"steps": u["steps"], "target": u.get("target") or "",
                    "confidence": u.get("confidence") or 0.5,
                    "source": "npc", "ts": time.time()}
    except Exception:
        pass
    return None


def learn_from_answer(world, text, state=None):
    """显式调用才建立指引（由她自己决定走这条路线时）。"""
    h = parse_hint(text, state, world)
    if h:
        return start(world, h["steps"], h.get("target") or "", "npc",
                     h.get("confidence") or 0.5)
    return None
