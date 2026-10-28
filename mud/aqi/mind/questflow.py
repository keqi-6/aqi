"""任务推进：jq 一步做完后，先回 jq 看下一步/复命，而不是重复做同一步。"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")

def pending(world):
    return bool((world or {}).get("quest_report"))

def note_action(world, action):
    world["quest_report"] = True
    world["quest_report_action"] = str(action)[:60]
    world["quest_report_ts"] = time.time()
    world["jq_ts"] = 0  # 下一步强制刷新

def clear(world):
    world.pop("quest_report", None)
    world.pop("quest_report_action", None)
    world.pop("quest_report_ts", None)

def same(a, b):
    return "".join(str(a or "").lower().split()) == "".join(str(b or "").lower().split())
