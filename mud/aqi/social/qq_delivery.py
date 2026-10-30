"""QQ 投递前唯一入口：policy → route → mark。

顺序有意义：route 失败不能记一次回复；私聊/群聊可见性由 Envelope 校验。
§143 的新消息等待不在这里，仍在发送层。
"""
import asyncio

from aqi.core.envelope import Envelope
from aqi.core.router import route
from aqi.social import qq_policy


async def reconcile(text, key, trigger, event=None, lock=None, timeout=0.8):
    """§143：发送前短暂等待同会话新消息；有 pending 才重写，否则原文返回。"""
    try:
        import bus
        from aqi.social import reconcile as _rec
        from aqi.core import llmcfg
        rows = bus.recent(600, "qq", n=80)
        pending = _rec.pending_after(rows, key, trigger)
        if not pending and event is not None:
            event.clear()
            try:
                await asyncio.wait_for(event.wait(), timeout=timeout)
            except (asyncio.TimeoutError, asyncio.CancelledError):
                pass
            rows = bus.recent(600, "qq", n=80)
            pending = _rec.pending_after(rows, key, trigger)
        if not pending:
            return text
        lock = lock or asyncio.Lock()
        async with lock:
            rows = bus.recent(600, "qq", n=80)
            pending = _rec.pending_after(rows, key, trigger)
            if not pending:
                return text
            recent = [r for r in rows
                      if r.get("conversation_key") == key
                      and r.get("kind") == "in"
                      and str(r.get("id") or "") != str(trigger)]
            prompt = _rec.build_prompt(text, pending, recent)
            out = await asyncio.wait_for(
                asyncio.to_thread(
                    llmcfg.ask_system,
                    "你是阿栖。只输出最终要发的中文；不要解释。",
                    prompt, temp=0.5, max_tokens=180,
                    module="reconcile", timeout=20, side="chat"),
                timeout=20)
            return _rec.choose_final(out) or text
    except Exception:
        return text


def prepare(text, group_id="", peer_id="", private=False, event_id="",
            private_refs=()):
    key = qq_policy.chat_key("" if private else group_id, peer_id)
    ok, why = qq_policy.allow(key, proactive=False)
    if not ok:
        return {"ok": False, "text": "", "key": key, "reason": "policy:" + str(why)}
    cur = "qq:private" if private else "qq:group"
    vis = "private" if private else "public"
    refs = [event_id] if event_id else []
    r = route(Envelope(target=cur, kind="reply", text=str(text or ""),
                       visibility=vis, responds_to=refs),
              cur, private_refs=private_refs)
    if not r.get("ok"):
        return {"ok": False, "text": "", "key": key, "reason": "route:" + str(r.get("reason"))}
    # 群聊的 policy mark 由灵犀 on_decorating_result 统一做；这里再 mark
    # 会让它紧接着的 allow 命中“间隔太短”，并在清标志前 return。
    if private:
        qq_policy.mark_reply(key)
    return {"ok": True, "text": str(text or ""), "key": key, "reason": ""}
