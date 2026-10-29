"""QQ 事件归一：bus 行 → 统一 Event；MUD 与心智共用同一个 view。

字段：id/ts/who/text/kind/channel/visibility/addressed/commitment/conversation_key。
- private 默认只属于 QQ 私聊，不进 MUD；
- 群聊/私聊靠 visibility 与 channel 标签区分，不按 source 整类清空。
"""

def normalize(row):
    r = dict(row or {})
    channel = str(r.get("channel") or r.get("channel_type") or "")
    vis = str(r.get("visibility") or ("private" if "private" in channel else "public"))
    return {
        "id": str(r.get("id") or ""),
        "ts": float(r.get("ts") or 0),
        "who": str(r.get("who") or ""),
        "text": str(r.get("text") or "")[:200],
        "kind": str(r.get("kind") or ""),
        "channel": channel,
        "visibility": vis,
        "addressed": bool(r.get("addressed")),
        "commitment": bool(r.get("commitment")),
        "conversation_key": str(r.get("conversation_key") or ""),
    }


def heard(rows, current="mud", k=3, now=None):
    """给当前上下文的注意力事件；私聊不跨到 MUD。"""
    from aqi.mind import attention
    evs = [normalize(r) for r in (rows or []) if (r or {}).get("kind") == "in"]
    return attention.select_events(evs, current=current, k=k, now=now)


def view(rows):
    """心智里的「别人的话」：点名/承诺进 addressed，其余进 known；私聊不跨。"""
    addr, known = [], []
    for raw in rows or []:
        e = normalize(raw)
        if e["visibility"] == "private" or not e["text"]:
            continue
        line = f"{e['who'] or 'QQ'}：{e['text'][:60]}"
        if e["addressed"] or e["commitment"]:
            addr.append(line)
        else:
            known.append(e["text"][:60])
    return addr[:2], known[:3]
