"""插件：值得注意的信息。内核只调度，不认识"价格"是什么。"""
import re
from aqi.social import notable


def on_action(ctx, action, result, state, room="", ok=True):
    raw = (result or {}).get("raw", "") if isinstance(result, dict) else str(result or "")
    facts = notable.extract(raw, room)  # 只保留结构化货物/价格
    # A2：NPC 对话/提示由 LLM 观察，不再用 TALK/HINT 正则替她判断。
    if re.search(r"(说道|答道|问道|笑道|喊道)[:：]", raw or ""):
        facts += notable.observe_notes(raw, room)
    if not facts:
        return None
    notable.save(facts, room)
    return [f["text"][:60] for f in facts][-3:]
