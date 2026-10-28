"""目标表：她打算做的事（对齐 projectBEA 的 objectives 表）。
写入者是模型：给她一段自己的回复，问「你答应/打算做什么」，只接受结构化结果。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json, time
from aqi.core import llmcfg
PATH = MUD + "/objectives.json"
EXTRACT_SYS = """你在读一个角色刚说出口的话。判断她在这段话里有没有**承诺或打算去做一件具体的事**（比如去看某处、去找某人、去试试什么）。
只输出 JSON：
{"plan": null}  或  {"plan": {"text": "一句具体的打算", "kind": "explore|quest|social|survive|other"}}
规则：
- 泛泛的“有空再聊”“你也注意身体”不算
- 只有她自己要做的事才算；对别人的建议不算
- 拿不准就输出 null"""

def _llm(sys, user, mx=120):
    return llmcfg.ask_system(sys, user, temp=0.2, max_tokens=mx, module="objectives", timeout=30)

def load():
    from aqi.core import runtime
    return runtime.load("objectives", [])

def save(items):
    from aqi.core import runtime
    runtime.save("objectives", items[-50:])

def add(text, kind="other", source="chat"):
    items = load()
    if any(i.get("status") in ("todo", "doing") and i["text"][:12] == text[:12] for i in items):
        return None
    it = {"id": int(time.time() * 1000), "text": text[:120], "kind": kind,
          "status": "todo", "source": source, "outcome": "",
          "created": time.strftime("%m-%d %H:%M"), "ts": time.time()}
    items.append(it); save(items)
    return it

def pending():
    now = time.time()
    return [i for i in load() if i.get("status") in ("todo", "doing")
            and now - float(i.get("ts") or 0) < 24 * 3600]

def close(oid, outcome=""):
    items = load()
    for i in items:
        if i["id"] == oid:
            i["status"] = "done"; i["outcome"] = outcome[:200]
    save(items)

def extract(reply):
    """模型驱动：从她的话里读出计划。"""
    try:
        out = _llm(EXTRACT_SYS, reply[:800])
        s = out[out.find("{"):out.rfind("}") + 1]
        d = json.loads(s)
        plan = d.get("plan")
        if plan and plan.get("text"):
            return add(plan["text"], plan.get("kind", "other"))
    except Exception:
        return None
    return None
