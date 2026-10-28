"""可供性：从房间描述/观察里学"这里能做什么"。
游戏会把可交互动作写在括号里，例如 (knock gate)；这是格式，不是语义猜测。
"""
import sys, re
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "affordances"
CMD = re.compile(r"\(([a-z][a-z ]{1,24})\)")

def extract(text):
    out = []
    for m in CMD.finditer(str(text or "")):
        c = m.group(1).strip().lower()
        if c and c not in out: out.append(c)
    return out

def learn(loc, text):
    loc = str(loc or "")
    if not loc: return []
    acts = extract(text)
    if not acts: return []
    d = runtime.load(KEY, {})
    e = d.setdefault(loc, {"cmds": [], "ts": 0})
    e["cmds"] = list(dict.fromkeys((e.get("cmds") or []) + acts))[-10:]
    import time; e["ts"] = time.time()
    runtime.save(KEY, d)
    return acts

def for_room(loc):
    return list((runtime.load(KEY, {}).get(str(loc or "")) or {}).get("cmds") or [])


CAP = {"bath": "wash", "wash": "wash", "clean": "wash",
       "remove": "dress", "wear": "dress",
       "fight": "fight", "kill": "fight",
       "follow": "follow", "ask": "ask", "give": "give"}

def capabilities(cmd):
    c = str(cmd or "").lower()
    for k, v in CAP.items():
        if c.startswith(k): return {v}
    return set()

def matching(tags, loc):
    want = set(tags or [])
    out = []
    for c in for_room(loc):
        if capabilities(c) & want: out.append(c)
    return out
