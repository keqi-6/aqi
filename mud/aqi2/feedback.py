"""从 CLI 结果学习事实：房间能否装水/睡觉，动作前后身体变化。"""
import time

def learn(cmd, raw, before=None, after=None):
    cmd = str(cmd or "").lower()
    raw = str(raw or "")
    facts = {}
    if cmd.startswith("fill"):
        if "没有地方可以装水" in raw:
            facts["water_room"] = False
        elif "装满清水" in raw or "灌满" in raw:
            facts["water_room"] = True
    if cmd.startswith("sleep"):
        if "一觉醒来" in raw:
            facts["sleep_room"] = True
            facts["sleep_ok"] = True
        elif "不是你能睡的地方" in raw:
            facts["sleep_room"] = False
        elif "三分钟内睡过" in raw:
            facts["sleep_cooldown"] = True
    if before and after:
        for k in ("water", "food", "qi", "jing", "jingli", "neili"):
            b, a = before.get(k), after.get(k)
            if b is not None and a is not None and b != a:
                facts.setdefault("changes", {})[k] = a - b
    return facts
