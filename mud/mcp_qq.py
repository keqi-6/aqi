"""QQ MCP 服务器：把 QQ 群也变成 agent 的一个"世界"（只读+受限发送）。
安全：白名单群/人、发送限速、长度上限。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import json, os, sys, time, urllib.request

sys.path.insert(0, MUD + "")
ONEBOT = "http://127.0.0.1:3000"
GROUP = int(os.environ.get("AQI_QQ_GROUP") or 0)
OWNER = int(os.environ.get("AQI_QQ_OWNER") or 0)
BUS = MUD + "/bus.jsonl"
_last_send = {"ts": 0}

TOOLS = [
    {"name": "qq_status", "description": "QQ 是否在线", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "qq_recent", "description": "最近群里收到的消息（默认不含私聊；私聊需显式 allow_private）",
     "inputSchema": {"type": "object", "properties": {"minutes": {"type": "integer"},
                                                        "limit": {"type": "integer"},
                                                        "allow_private": {"type": "boolean"}}}},
    {"name": "qq_send", "description": "在群里说一句话（白名单群，限速 10 秒一条）",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "group_id": {"type": "integer"}},
                     "required": ["text"]}},
]

def _api(action, payload):
    req = urllib.request.Request(f"{ONEBOT}/{action}", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=10))

def _status():
    try:
        st = _api("get_status", {})
        return {"online": (st.get("data") or {}).get("online"), "good": (st.get("data") or {}).get("good")}
    except Exception as e:
        return {"online": False, "error": str(e)}

def _recent(minutes=15, limit=10, allow_private=False):
    now = time.time(); out = []
    try:
        for line in open(BUS, encoding="utf-8"):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("source") != "qq": continue
            if now - r.get("ts", 0) > minutes * 60: continue
            if not allow_private and (r.get("visibility") == "private"
                                     or r.get("channel") == "qq:private"):
                continue
            out.append({"t": r.get("t"), "who": r.get("who"), "kind": r.get("kind"),
                        "text": r.get("text"), "conversation_key": r.get("conversation_key")})
        return out[-int(limit):]
    except FileNotFoundError:
        return []

def _send(text, group_id=None):
    if os.environ.get("AQI_QQ_READONLY") == "1":
        return {"ok": False, "error": "只读模式：试点阶段禁止发送"}
    gid = int(group_id or GROUP)
    if not GROUP:
        return {"error": "AQI_QQ_GROUP is required"}
    if gid != GROUP:
        return {"ok": False, "error": "不在白名单群"}
    if not text or len(text) > 200:
        return {"ok": False, "error": "内容为空或过长"}
    if time.time() - _last_send["ts"] < 10:
        return {"ok": False, "error": "发太快了（10 秒限速）"}
    r = _api("send_group_msg", {"group_id": gid, "message": text})
    _last_send["ts"] = time.time()
    return {"ok": r.get("status") == "ok", "id": (r.get("data") or {}).get("message_id")}

def handle(req):
    m, rid = req.get("method"), req.get("id")
    if m == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}}, "serverInfo": {"name": "aqi-qq", "version": "1.0"}}}
    if m == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if m == "tools/call":
        p = req.get("params") or {}; name = p.get("name"); a = p.get("arguments") or {}
        try:
            if name == "qq_status": out = _status()
            elif name == "qq_recent": out = _recent(a.get("minutes") or 15, a.get("limit") or 10, bool(a.get("allow_private")))
            elif name == "qq_send": out = _send(str(a.get("text") or ""), a.get("group_id"))
            else: return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "unknown tool"}}
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"isError": True, "content": [{"type": "text", "text": str(e)}]}}
    if m == "notifications/initialized": return None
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
