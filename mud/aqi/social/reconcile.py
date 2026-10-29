"""同一会话的旧 draft + 新消息：发送前重新思考，而不是直接发旧回复。"""
import time


def _ts(r):
    try:
        return float(r.get("ts") or 0)
    except Exception:
        return 0.0


def pending_after(rows, conversation_key, trigger_id="", trigger_ts=None):
    rows = [r for r in (rows or []) if r.get("conversation_key") == conversation_key]
    if trigger_ts is None:
        for r in rows:
            if str(r.get("id") or "") == str(trigger_id or ""):
                trigger_ts = _ts(r)
                break
    trigger_ts = float(trigger_ts or 0)
    out = []
    for r in rows:
        if str(r.get("id") or "") == str(trigger_id or ""):
            continue
        if str(r.get("kind") or "") != "in":
            continue
        if _ts(r) > trigger_ts:
            out.append(r)
    out.sort(key=_ts)
    return out


def _line(r):
    who = str(r.get("who") or r.get("author_identity") or "?")
    txt = str(r.get("text") or "").strip().replace("\n", " ")
    return f"{who}: {txt[:120]}"


def build_prompt(draft, pending, recent=None):
    draft = str(draft or "").strip()
    pending = list(pending or [])
    recent = list(recent or [])
    lines = [
        "你是阿栖。你刚才写了一条回复草稿，但还没有发送。",
        "在你写草稿期间，同一个群/私聊又来了消息。群里可能同时有多个话题。",
        "请把草稿和新消息一起重新想一遍，决定最终怎么回：",
        "- 草稿仍然合适：输出草稿（可轻微改写）",
        "- 新消息使草稿过时/不完整：输出整合后的回复",
        "- 不该回：只输出 [SILENT]",
        "不要解释，不要复述草稿；只输出最终回复。",
        "",
        "【草稿】",
        draft,
        "",
        "【新消息】",
    ]
    lines.extend(_line(r) for r in pending) if pending else lines.append("（无）")
    if recent:
        lines += ["", "【同会话最近上下文】"]
        lines.extend(_line(r) for r in recent[-12:])
    return "\n".join(lines)


def choose_final(raw):
    t = str(raw or "").strip()
    if t.upper() in ("[SILENT]", "SILENT", "[silent]"):
        return ""
    return t
