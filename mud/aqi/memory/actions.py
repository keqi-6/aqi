"""动作知识：不是"我知道有哪些命令"，而是"她试过哪些、结果如何"。
存进 core.store 的 actions 命名空间。
- 每个命令一条：试过几次、成功几次、失败几次、最近一次输出、help 文本
- 没试过的命令 = 未知；未知才会触发好奇
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json
from aqi.core import store as S
from aqi.memory import facade

NS = "actions"

def _get(cmd):
    hits = S.query(NS, cmd, k=8)
    for h in hits:
        if h["text"].split("（")[0] == cmd or h["text"].startswith(cmd + "（"):
            return h
    return None

def note(cmd, ok, output="", diff=None, kind="tried"):
    """记录一次尝试：成功/失败、看到了什么、状态怎么变。"""
    cmd = (cmd or "").strip().split(" ")[0].lower()
    if not cmd: return None
    owner = _get(cmd)
    meta = {"cmd": cmd, "ok": ok, "out": (output or "")[-120:], "diff": diff or {}}
    if owner:
        import sqlite3
        c = sqlite3.connect(S.DB)
        row = c.execute("SELECT meta, conf FROM docs WHERE id=?", (owner["id"],)).fetchone()
        try: m = json.loads(row[0] or "{}")
        except Exception: m = {}
        m.setdefault("ok", 0); m.setdefault("fail", 0)
        m["ok" if ok else "fail"] += 1
        m["out"] = meta["out"]
        if diff: m["last_diff"] = diff
        conf = min(1.0, 0.5 + 0.1 * (m["ok"] - m["fail"]))
        c.execute("UPDATE docs SET meta=?, conf=?, updated=? WHERE id=?", (json.dumps(m, ensure_ascii=False), conf, __import__("time").time(), owner["id"]))
        c.commit(); c.close()
        return owner["id"]
    return facade.put(NS, f"{cmd}（试过）", kind=kind, meta=meta, world="mud",
                 conf=0.6 if ok else 0.35, importance=0.6)

def learn_help(cmd, help_text):
    """help <cmd> 的产出：这是游戏自己告诉她的，比任何人的解释可靠。"""
    cmd = (cmd or "").strip().lower()
    if not cmd or len(help_text or "") < 10: return None
    return facade.put(NS, f"{cmd}（游戏说明）", kind="help",
                 meta={"cmd": cmd, "help": help_text[:500]}, conf=0.9, importance=0.8)

def known():
    return S.query(NS, "（试过）", k=50)

def brief(n=5):
    """给决策上下文的一行摘要：试过的命令成/败 + 游戏说明。"""
    parts = []
    try:
        for h in known()[:n]:
            m = h.get("meta") or {}
            cmd = m.get("cmd") or str(h.get("text") or "").split("（")[0]
            parts.append(f"{cmd} 成{int(m.get('ok', 0))}/败{int(m.get('fail', 0))}")
    except Exception:
        pass
    try:
        helps = S.query(NS, "（游戏说明）", k=n)
        if helps:
            parts.append("有说明：" + "、".join(str(h.get("text") or "").split("（")[0] for h in helps))
    except Exception:
        pass
    return "；".join(parts)


def suggest(known_cmds=None):
    """挑一个还没试过的命令（来自游戏自己的命令表）。"""
    tried = set()
    for h in S.query(NS, "（试过）", k=200) + S.query(NS, "（游戏说明）", k=200):
        c = (h.get("meta") or {})
        cmd = c.get("cmd") if isinstance(c, dict) else None
        if not cmd:
            cmd = h["text"].split("（")[0]
        tried.add(str(cmd).strip().lower())
    try:
        names = open(MUD + "/commands_names.txt", encoding="utf-8").read()
    except Exception:
        return None
    import re
    """从命令名索引里挑一个没试过的（不挑危险动作）。"""
    DANGER = {"quit", "suicide", "drop", "give", "sell", "follow", "team", "kill", "fight", "steal", "throw"}
    for line in names.splitlines():
        for tok in re.findall(r"[a-z]{2,16}", line.lower()):
            if tok in DANGER: continue
            if tok not in tried and len(tok) >= 3:
                return tok
    return None

if __name__ == "__main__":
    note("look", True, "你看到一间酒铺", {"location": ("a", "b")})
    print("建议试试:", suggest())
    print("已知:", [h["text"] for h in known()][:5])
