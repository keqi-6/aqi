"""目标表：她打算做的事（对齐 projectBEA 的 objectives 表）。
写入者是模型：给她一段自己的回复，问「你答应/打算做什么」，只接受结构化结果。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
import json, time
from aqi.core import llmcfg
EXTRACT_SYS = """你在读一个角色刚说出口的话。判断她在这段话里有没有**承诺或打算去做一件具体的事**（比如去看某处、去找某人、去试试什么）。
只输出 JSON：
{"plan": null}  或  {"plan": {"text": "一句具体的打算", "kind": "explore|quest|social|survive|other"}}
规则：
- 泛泛的“有空再聊”“你也注意身体”不算
- 只有她自己要做的事才算；对别人的建议不算
- 拿不准就输出 null"""

def _llm(sys, user, mx=120, side="game"):
    return llmcfg.ask_system(sys, user, temp=0.2, max_tokens=mx, module="objectives",
                             timeout=30, side=side)

def load():
    """视图：不再另存一份，直接映射 intentions。"""
    from aqi.mind import intentions as I
    return [{"id": i["id"], "text": i["goal"], "kind": i.get("kind", "other"),
             "status": "done" if i.get("status") == "done" else ("todo" if i.get("status") == "active" else "dropped"),
             "source": i.get("source", "self"), "ts": i.get("created", 0),
             "created": time.strftime("%m-%d %H:%M", time.localtime(i.get("created", 0)))}
            for i in I.all()]

def save(items):
    return None

def add(text, kind="other", source="chat"):
    from aqi.mind import intentions as I
    return I.add(text, why="我在群里说过", source=source, kind=kind)

def pending():
    from aqi.mind import intentions as I
    return [{"id": i["id"], "text": i["goal"], "kind": i.get("kind", "other"),
             "status": "todo", "source": i.get("source", "self")}
            for i in I.all() if i.get("status") == "active" and i.get("source") in ("chat", "promise", "nav")]

def close(oid, outcome=""):
    from aqi.mind import intentions as I
    return I.complete(oid, outcome) if any(i["id"] == oid for i in I.all()) else None

def extract(reply, side="game"):
    """模型驱动：从她的话里读出计划，直接进 intentions。

    side：这段回复是在哪说的——QQ 侧传 "chat"，记账进聊天预算。
    """
    try:
        out = _llm(EXTRACT_SYS, reply[:800], side=side)
        s = out[out.find("{"):out.rfind("}") + 1]
        d = json.loads(s)
        plan = d.get("plan")
        if plan and plan.get("text"):
            return add(plan["text"], plan.get("kind", "other"), source="chat")
    except Exception:
        return None
    return None
