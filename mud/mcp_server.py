"""MUD MCP 服务器：把她的"身体"暴露成 MCP 工具，任何 DSH/agent 都能驱动。
协议：JSON-RPC 2.0 over stdio（initialize / tools/list / tools/call）。
"""
import json, sys, time

sys.path.insert(0, "/opt/qqbot/mud")
import body as gbody

B = gbody.Body()
TOOLS = [
    {"name": "mud_perceive", "description": "看她当前的处境（房间/出口/背包/数值/原始屏幕）",
     "inputSchema": {"type": "object", "properties": {"full": {"type": "boolean"}}}},
    {"name": "mud_act", "description": "让她在游戏里做一个动作，返回原始回显",
     "inputSchema": {"type": "object", "properties": {"cmd": {"type": "string"}}, "required": ["cmd"]}},
    {"name": "mud_recent", "description": "她最近的经历（情景记忆）",
     "inputSchema": {"type": "object", "properties": {"n": {"type": "integer"}}}},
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

def _recent(n=5):
    import core.store as S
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
