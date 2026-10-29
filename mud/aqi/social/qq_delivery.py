"""QQ 投递前唯一入口：policy → route → mark。

顺序有意义：route 失败不能记一次回复；私聊/群聊可见性由 Envelope 校验。
§143 的新消息等待不在这里，仍在发送层。
"""
from aqi.core.envelope import Envelope
from aqi.core.router import route
from aqi.social import qq_policy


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
    qq_policy.mark_reply(key)
    return {"ok": True, "text": str(text or ""), "key": key, "reason": ""}
