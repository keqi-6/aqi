"""目标表：她打算做的事（对齐 projectBEA 的 objectives 表）。
写入者是模型：给她一段自己的回复，问「你答应/打算做什么」，只接受结构化结果。
"""
import json, os, time, urllib.request

PATH = "/opt/qqbot/mud/objectives.json"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"

EXTRACT_SYS = """你在读一个角色刚说出口的话。判断她在这段话里有没有**承诺或打算去做一件具体的事**（比如去看某处、去找某人、去试试什么）。
只输出 JSON：
{"plan": null}  或  {"plan": {"text": "一句具体的打算", "kind": "explore|quest|social|survive|other"}}
规则：
- 泛泛的“有空再聊”“你也注意身体”不算
- 只有她自己要做的事才算；对别人的建议不算
- 拿不准就输出 null"""

def _llm(sys, user, mx=120):
    body = json.dumps({"model": "deepseek-chat", "messages": [
        {"role": "system", "content": sys}, {"role": "user", "content": user}],
        "temperature": 0.2, "max_tokens": mx}).encode()
    req = urllib.request.Request(API, data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    return json.load(urllib.request.urlopen(req, timeout=30))["choices"][0]["message"]["content"].strip()

def load():
    try: return json.load(open(PATH, encoding="utf-8"))
    except Exception: return []

def save(items):
    json.dump(items[-50:], open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def add(text, kind="other", source="chat"):
    items = load()
    if any(i.get("status") in ("todo", "doing") and i["text"][:12] == text[:12] for i in items):
        return None
    it = {"id": int(time.time() * 1000), "text": text[:120], "kind": kind,
          "status": "todo", "source": source, "outcome": "",
          "created": time.strftime("%m-%d %H:%M")}
    items.append(it); save(items)
    return it

def pending():
    return [i for i in load() if i.get("status") in ("todo", "doing")]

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
