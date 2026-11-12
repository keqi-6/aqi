"""MUD MCP 服务器：把她的"身体"暴露成 MCP 工具，任何 DSH/agent 都能驱动。
协议：JSON-RPC 2.0 over stdio（initialize / tools/list / tools/call）。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import json, sys

sys.path.insert(0, MUD + "")
from aqi2.cli_body import CLIBody
B = CLIBody()  # 只走 cli_service 的 socket，不自建 MudCLI / 第二身体
TOOLS = [
    {"name": "mud_perceive", "description": "看她当前的处境（房间/出口/背包/数值/原始屏幕）",
     "inputSchema": {"type": "object", "properties": {"full": {"type": "boolean"}}}},
    {"name": "mud_act", "description": "让她在游戏里做一个动作，返回原始回显",
     "inputSchema": {"type": "object", "properties": {"cmd": {"type": "string"}}, "required": ["cmd"]}},
    {"name": "mud_recent", "description": "她最近的经历（情景记忆）",
     "inputSchema": {"type": "object", "properties": {"n": {"type": "integer"}}}},
    {"name": "memory_recall", "description": "按问题检索她的记忆（可指定世界 mud/qq）",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "k": {"type": "integer"},
                                                     "world": {"type": "string"}},
                     "required": ["query"]}},
    {"name": "memory_note", "description": "把一件事记进她的记忆",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "kind": {"type": "string"}},
                     "required": ["text"]}},
    {"name": "memory_forget", "description": "让她忘掉一条记忆（按内容找最像的）",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "reason": {"type": "string"}},
                     "required": ["text"]}},
    {"name": "memory_related", "description": "找和某条记忆相关的其它记忆",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "k": {"type": "integer"}},
                     "required": ["text"]}},
    {"name": "persona_get", "description": "取她此刻的人格与处境（聊天/决策前先读）",
     "inputSchema": {"type": "object", "properties": {}}},
]

def _perceive(full=False):
    st = B.snapshot(full)
    return {"location": st.get("location"), "exits": st.get("exits"),
            "items": st.get("room_items"), "inventory": st.get("inventory"),
            "hp": st.get("hp_num"), "status": st.get("status_text"),
            "screen": st.get("screen")}

def _act(cmd):
    r = B.act(cmd)
    return {"cmd": r.get("cmd"), "raw": (r.get("raw") or "")[-600:]}

def _recall(query, k=5, world="mud"):
    from aqi.core import store as S
    out = []
    for ns in ("facts", "events", "self"):
        for h in S.query(ns, query, k=int(k), world=world or None):
            out.append({"from": ns, "text": h["text"][:120]})
    return out[:int(k) * 2]

def _note(text, kind="event"):
    from aqi.core import store as S
    i = S.put("events", text, kind=kind, importance=0.6)
    return {"ok": bool(i)}

def _forget(text, reason=""):
    from aqi.core import store as S
    for ns in ("events", "facts", "notes"):
        hits = S.query(ns, text, k=1)
        if hits:
            S.invalidate(hits[0]["id"], reason or "她说不想记这个")
            return {"ok": True, "forgot": hits[0]["text"][:80]}
    return {"ok": False, "error": "没找到相近的记忆"}

def _related(text, k=3):
    from aqi.core import store as S
    for ns in ("facts", "events"):
        hits = S.query(ns, text, k=1)
        if hits:
            return S.related(hits[0]["id"], k=int(k))
    return []

def _persona():
    import json
    out = []
    try:
        st = json.load(open(MUD + "/state.json", encoding="utf-8"))
        if st.get("recent"): out.append("【近况】" + str(st["recent"])[:200])
        if st.get("mood"):   out.append("【心境】" + str(st["mood"]))
        if st.get("traits"): out.append("【性格】" + "；".join(st["traits"][-3:]))
        if st.get("focal"):  out.append("【最近琢磨】" + "、".join(st["focal"][:3]))
    except Exception: pass
    try: out.append("【本子】" + open(MUD + "/self.md", encoding="utf-8").read().strip()[-400:])
    except Exception: pass
    try: out.append("【常识】" + open(MUD + "/commonsense.md", encoding="utf-8").read().strip()[:400])
    except Exception: pass
    try:
        import affect; out.append("【情绪】" + affect.tone())
    except Exception: pass
    try:
        from aqi.memory import memory_os
        m = [x["text"][:60] for x in memory_os.working(3, world="mud")]
        q = [x["text"][:60] for x in memory_os.working(3, world="qq")]
        if m: out.append("【记得的事】" + "；".join(m))
        if q: out.append("【群里的近事】" + "；".join(q))
    except Exception: pass
    return "\n".join(out)

def _recent(n=5):
    from aqi.core import store as S
    return [h["text"] for h in S.query("events", "最近", k=int(n))]

def handle(req):
    method = req.get("method")
    rid = req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "aqi-mud", "version": "1.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = req.get("params") or {}
        name = p.get("name"); args = p.get("arguments") or {}
        try:
            if name == "mud_perceive": out = _perceive(bool(args.get("full")))
            elif name == "mud_act":     out = _act(str(args.get("cmd") or ""))
            elif name == "mud_recent":  out = _recent(args.get("n") or 5)
            elif name == "memory_recall": out = _recall(str(args.get("query") or ""), args.get("k") or 5,
                                                         str(args.get("world") or "mud"))
            elif name == "memory_note":   out = _note(str(args.get("text") or ""), args.get("kind") or "event")
            elif name == "memory_forget":  out = _forget(str(args.get("text") or ""), str(args.get("reason") or ""))
            elif name == "memory_related": out = _related(str(args.get("text") or ""), args.get("k") or 3)
            elif name == "persona_get":   out = _persona()
            else: return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "unknown tool"}}
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"isError": True, "content": [{"type": "text", "text": f"出错了: {e}"}]}}
    if method == "notifications/initialized":
        return None
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found"}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try: req = json.loads(line)
        except Exception: continue
        resp = handle(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n"); sys.stdout.flush()

if __name__ == "__main__":
    main()
