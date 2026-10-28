"""经验回灌：把教训、失败命令、已验证配方带进当前决策。
不是新存储，只是读已有的 lessons/skills/recipes/behavior。
"""
import sys
sys.path.insert(0, "/opt/qqbot/mud")

def brief(state=None, world=None, n=2):
    state = state or {}; world = world or {}
    parts = []
    try:
        from aqi.memory import lessons
        ls = lessons.recent(n)
        if ls: parts.append("教训：" + "；".join(str(x)[:40] for x in ls))
    except Exception:
        pass
    try:
        from aqi.memory import skills
        bad = [s for s in skills._all() if int(s.get("fail", 0)) >= 2 and int(s.get("fail", 0)) > int(s.get("ok", 0))]
        bad.sort(key=lambda x: -int(x.get("fail", 0)))
        if bad: parts.append("别再用：" + "、".join(s["cmd"][:14] for s in bad[:2]))
    except Exception:
        pass
    try:
        from aqi.mind import intentions, behavior
        it = intentions.current()
        if it:
            ch = behavior.lookup(it.get("goal", ""), state, world)
            if ch: parts.append("记得怎么做：" + " → ".join(str(x) for x in ch[:4]))
    except Exception:
        pass
    return "；".join(parts)[:240]
