"""访谈式自检：像 Generative Agents 的 interview，问她“现在/刚才/答应过什么”。
只读统一状态，不写；用于评估一致性，不用于生成回复。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")

def snapshot(world=None):
    from aqi.mind import selfstate
    n = selfstate.now()
    return {
        "where": n.get("where") or "",
        "task": n.get("task") or "",
        "task_hint": n.get("task_hint") or "",
        "last_action": n.get("last_action") or "",
        "commitments": n.get("commitments") or [],
        "focus": n.get("focus") or "",
        "selfstate_age_s": round(time.time() - float(n.get("updated") or 0), 1),
        "recent_game": selfstate.recent_game(3),
    }

def questions():
    return ["你现在在哪？", "你刚才在游戏里做了什么？", "你手头有什么任务？",
            "你答应过谁什么？", "你现在心里什么感觉？"]

def facts(world=None):
    s = snapshot(world)
    out = []
    if s["where"]: out.append(s["where"])
    if s["last_action"]: out.append(s["last_action"])
    if s["task_hint"]: out.append(s["task_hint"])
    out += [f"答应：{x}" for x in s["commitments"]]
    return out

def check(answer, world=None):
    """粗查：回答覆盖了哪些当前事实。不做对错判决，只给覆盖表。"""
    a = str(answer or "")
    hit, miss = [], []
    for f in facts(world):
        key = str(f).replace("答应：", "")[:12]
        (hit if key and key in a else miss).append(f)
    return {"covered": hit, "missing": miss}

if __name__ == "__main__":
    import json
    s = snapshot()
    print(json.dumps(s, ensure_ascii=False, indent=1))
    for q in questions(): print(q)
