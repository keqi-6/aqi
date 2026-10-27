"""插件：值得注意的信息。内核只调度，不认识"价格"是什么。"""
from aqi.social import notable
def on_action(ctx, action, result, state, room="", ok=True):
    raw = (result or {}).get("raw", "") if isinstance(result, dict) else str(result or "")
    facts = notable.extract(raw, room)
    if not facts: return None
    notable.save(facts, room)
    return [f["text"][:60] for f in facts][-3:]
